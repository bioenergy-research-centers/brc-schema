'''Transform OSTI metadata to BRC schema or vice-versa'''

import html
from pathlib import Path
import re
from urllib.parse import quote

import yaml

from linkml_map.transformer.object_transformer import ObjectTransformer
from linkml_map.utils import eval_utils
from linkml_runtime import SchemaView

from brc_schema.util import taxonomy


MODULE_DIR = Path(__file__).resolve().parent
SCHEMA_DIR = MODULE_DIR / "schema"
TRANSFORM_DIR = MODULE_DIR / "transform"

BRC_SCHEMA_PATH = SCHEMA_DIR / "brc_schema.yaml"
OSTI_SCHEMA_PATH = SCHEMA_DIR / "osti_schema.yaml"
BRC_TO_OSTI_TR_PATH = TRANSFORM_DIR / "brc_to_osti.yaml"
OSTI_TO_BRC_TR_PATH = TRANSFORM_DIR / "osti_to_brc.yaml"

BRC_CONTRACTS = {
    "SC0018420": "CABBI",
    "SC0018409": "GLBRC",
    "AC36-08GO28308": "CBI",
    "AC02-05CH11231": "JBEI",
}

BRC_ALIASES = {
    "CABBI": "CABBI",
    "CENTER FOR ADVANCED BIOENERGY AND BIOPRODUCTS INNOVATION": "CABBI",
    "CBI": "CBI",
    "CENTER FOR BIOENERGY INNOVATION": "CBI",
    # BESC preceded CBI; legacy BESC data is treated as CBI data.
    "BESC": "CBI",
    "BIOENERGY SCIENCE CENTER": "CBI",
    "GLBRC": "GLBRC",
    "GREAT LAKES BIOENERGY RESEARCH CENTER": "GLBRC",
    "JBEI": "JBEI",
    "JOINT BIOENERGY INSTITUTE": "JBEI",
}

# Mapping from BRC DatasetTopicEnum values to the OSTI subject category code
# emitted on submission. Codes follow the official OSTI subject category list
# (SubjectCategories.pdf). Several topics deliberately share a code (e.g.
# Genetic Engineering, Enzymes & Proteins, and Microbiology all map to "59"),
# so the reverse mapping below picks a single canonical topic per code.
TOPIC_TO_OSTI_SUBJECT = {
    "Genetic Engineering": "59",
    "Plant Biology": "60",
    "Microbiology": "59",
    "Analytics & Methods": "37",
    "Enzymes & Proteins": "59",
    "Biomass & Feedstock": "09",
    "Bioenergy Production": "09",
    "Process Engineering": "42",
    "Environmental Science & Sustainability": "54",
    "Chemistry": "37",
    "Materials Science & Bioproducts": "36",
    "Computational Biology & Modeling": "97",
    "Microscopy & Imaging": "47",
}

# Reverse mapping: OSTI subject category code -> canonical BRC topic, used when
# importing OSTI records. Includes the codes our topics emit plus extra
# bioenergy-adjacent codes (and the legacy "55") that turn up on real OSTI
# records, so imports land on a real topic instead of "Unknown". These extra
# codes are import-only; they are never emitted by TOPIC_TO_OSTI_SUBJECT.
OSTI_SUBJECT_TO_TOPIC = {
    "08": "Bioenergy Production",       # Hydrogen
    "09": "Biomass & Feedstock",        # Biomass Fuels
    "10": "Bioenergy Production",       # Synthetic Fuels
    "36": "Materials Science & Bioproducts",  # Materials Science
    "37": "Chemistry",                  # Inorganic/Organic/Physical/Analytical Chemistry
    "38": "Chemistry",                  # Radiation/Radio/Nuclear Chemistry
    "42": "Process Engineering",        # Engineering
    "47": "Microscopy & Imaging",       # Other Instrumentation
    "54": "Environmental Science & Sustainability",  # Environmental Sciences
    "55": "Microbiology",               # legacy Biology & Medicine, Basic Studies
    "58": "Environmental Science & Sustainability",  # Geosciences
    "59": "Microbiology",               # Basic Biological Sciences
    "60": "Plant Biology",              # Applied Life Sciences
    "75": "Materials Science & Bioproducts",  # Condensed Matter Physics
    "77": "Materials Science & Bioproducts",  # Nanoscience and Nanotechnology
    "97": "Computational Biology & Modeling",  # Mathematics and Computing
}

# Canonical (lower-cased) OSTI labels for the subject codes we recognise.
# Used to confirm a two-digit prefix in a free-text keyword (e.g.
# "09 BIOMASS FUELS") really is an OSTI subject and not an incidental number
# such as "37 degrees" or "55 mM". Mirrors OSTI_SUBJECT_TO_TOPIC.
OSTI_SUBJECT_LABELS = {
    "08": "hydrogen",
    "09": "biomass fuels",
    "10": "synthetic fuels",
    "36": "materials science",
    "37": "inorganic, organic, physical, and analytical chemistry",
    "38": "radiation chemistry, radiochemistry, and nuclear chemistry",
    "42": "engineering",
    "47": "other instrumentation",
    "54": "environmental sciences",
    "55": "biology and medicine",
    "58": "geosciences",
    "59": "basic biological sciences",
    "60": "applied life sciences",
    "75": "condensed matter physics, superconductivity and superfluidity",
    "77": "nanoscience and nanotechnology",
    "97": "mathematics and computing",
}

# A keyword fragment that begins with a two-digit code followed by a word
# boundary, e.g. "09 BIOMASS FUELS". The \b prevents matching "13C" or "16S".
_OSTI_CODE_KEYWORD_RE = re.compile(r"^\s*(\d{2})\b\s*(.*)$")

# Topic used when no OSTI subject information can be mapped, so the required
# `topic` slot is always populated for imported records.
UNKNOWN_TOPIC = "Unknown"


def _attr(obj, name, default=None):
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _normalize_email(value):
    if isinstance(value, list):
        for item in value:
            if item:
                return item
        return None
    return value or None


def _full_name(first_name=None, middle_name=None, last_name=None):
    parts = [part for part in [first_name, middle_name, last_name] if part]
    return " ".join(parts) if parts else None


def _split_name(name):
    parts = str(name).strip().split() if name else []
    if not parts:
        return None, None, None
    if len(parts) == 1:
        return None, None, parts[0]
    first_name = parts[0]
    last_name = parts[-1]
    middle_name = " ".join(parts[1:-1]) if len(parts) > 2 else None
    return first_name, middle_name, last_name


def _brc_contract(brc):
    return {brc_value: contract for contract, brc_value in BRC_CONTRACTS.items()}.get(brc)


def _brc_research_org(brc):
    return {
        "CABBI": {
            "type": "RESEARCHING",
            "name": "Center for Advanced Bioenergy and Bioproduct Innovation (CABBI), Urbana, IL (United States)",
        },
        "CBI": {
            "type": "RESEARCHING",
            "name": "Oak Ridge National Laboratory (ORNL), Oak Ridge, TN (United States)",
        },
        "GLBRC": {
            "type": "RESEARCHING",
            "name": "Great Lakes Bioenergy Research Center (GLBRC), Madison, WI (United States)",
            "ror_id": "01ca2by25",
        },
        "JBEI": {
            "type": "RESEARCHING",
            "name": "Joint Bioenergy Institute (JBEI), Emeryville, CA (United States)",
            "ror_id": "03ww55028",
        },
    }.get(brc)


def _osti_award_identifier_type(award_number):
    if not award_number:
        return None

    normalized = str(award_number).strip().upper()
    known_doe_contracts = {contract.upper() for contract in [
        "SC0018420",
        "SC0018409",
        "AC36-08GO28308",
        "AC02-05CH11231",
    ]}

    if normalized in known_doe_contracts:
        return "CN_DOE"
    if normalized.startswith("DE-"):
        return "CN_DOE"
    if re.match(r"^SC\d+$", normalized):
        return "CN_DOE"
    if re.match(r"^[A-Z]{2}\d{2}-\d{2}[A-Z]{2}\d+$", normalized):
        return "CN_DOE"
    return "CN_NONDOE"


def _dedupe(items):
    deduped = []
    for item in items:
        if item not in deduped:
            deduped.append(item)
    return deduped


def _normalize_date(value):
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", value)
    if match:
        return match.group(1)
    return value


def _normalize_doi(value):
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    value = re.sub(r"^doi:\s*", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value, flags=re.IGNORECASE)
    return value or None


def _normalize_contract(value):
    if value is None:
        return None
    value = str(value).strip().upper()
    if not value:
        return None
    value = re.sub(r"\s+", "", value)
    if value.startswith("DE-"):
        value = value[3:]
    elif value.startswith("DE") and len(value) > 2 and value[2:].startswith(("AC", "SC")):
        value = value[2:]
    return value


def _contract_values(value):
    values = []
    for item in _as_list(value):
        if item is None:
            continue
        for part in re.split(r"[,;|]", str(item)):
            normalized = _normalize_contract(part)
            if normalized:
                values.append(normalized)
    return values


def _brc_from_text(value):
    if value is None:
        return None
    value = str(value).strip().upper()
    if not value:
        return None
    for alias, brc in BRC_ALIASES.items():
        if alias == value:
            return brc
        if len(alias) <= 5 and re.search(rf"\b{re.escape(alias)}\b", value):
            return brc
        if len(alias) > 5 and alias in value:
            return brc
    return None


def build_brc_keywords(keywords, subjects):
    source_keywords = keywords or subjects
    if not source_keywords:
        return None
    result = []
    for item in source_keywords:
        if isinstance(item, str):
            for keyword in item.split(","):
                keyword = keyword.strip()
                if keyword:
                    result.append(keyword)
        elif item:
            result.append(str(item))
    return result or None


def _topic_text(topic):
    """Return the plain text of a topic, whether it is a string or enum."""
    if topic is None:
        return None
    text = _attr(topic, "text", topic)
    return str(text).strip() if text is not None else None


def _codes_from_keywords(keywords):
    """Pull OSTI subject codes out of free-text keyword strings.

    OSTI records frequently carry the subject as text such as
    "09 BIOMASS FUELS" in their keyword list (sometimes comma-joined into a
    single string). A leading two-digit number is only treated as a code
    when the trailing text matches the known OSTI label for that code, so
    incidental keywords like "37 degrees" are not misread as subjects.
    """
    codes = []
    for item in _as_list(keywords):
        if not isinstance(item, str):
            continue
        for fragment in item.split(","):
            match = _OSTI_CODE_KEYWORD_RE.match(fragment)
            if not match:
                continue
            code, rest = match.group(1), match.group(2).strip().lower()
            label = OSTI_SUBJECT_LABELS.get(code)
            if label and rest and (label.startswith(rest) or rest.startswith(label)):
                codes.append(code)
    return codes


def _topic_for_code(code):
    """Resolve a single OSTI code (string) to a BRC topic, or None.

    Accepts codes with or without a leading zero (e.g. "9" or "09") and
    resolves longer drill-down codes (e.g. "550200") to their two-digit
    parent.
    """
    if not code:
        return None
    topic = OSTI_SUBJECT_TO_TOPIC.get(code) or OSTI_SUBJECT_TO_TOPIC.get(code.zfill(2))
    if not topic and code.isdigit() and len(code) > 2:
        topic = OSTI_SUBJECT_TO_TOPIC.get(code[:2])
    return topic


def build_brc_topics(subject_category_code, keywords=None, subjects=None):
    """Map OSTI subject information to BRC topics.

    Topics are derived, in order of preference, from the OSTI
    ``subject_category_code`` field, any subject codes embedded in
    ``keywords`` (e.g. "09 BIOMASS FUELS"), and the legacy ``subjects``
    field. When nothing maps, returns ["Unknown"] so the required ``topic``
    slot is always populated; a curator can refine it later (or use "Other"
    for an identifiable topic that no existing value captures).
    """
    raw_codes = [
        str(value).strip()
        for value in _as_list(subject_category_code) + _as_list(subjects)
        if value is not None
    ]
    raw_codes.extend(_codes_from_keywords(keywords))

    topics = []
    for code in raw_codes:
        topic = _topic_for_code(code)
        if topic and topic not in topics:
            topics.append(topic)
    return topics or [UNKNOWN_TOPIC]


def build_osti_subject_category_codes(topic):
    """Map BRC topics to OSTI subject category codes, de-duplicated."""
    codes = []
    for value in _as_list(topic):
        code = TOPIC_TO_OSTI_SUBJECT.get(_topic_text(value))
        if code and code not in codes:
            codes.append(code)
    return codes or None


def build_brc_date(publication_date, entry_date):
    return _normalize_date(publication_date) or _normalize_date(entry_date)


def build_brc_optional_date(value):
    """Return an ISO date (YYYY-MM-DD) from an OSTI date, or None.

    Unlike build_brc_date, a value that is not an ISO date is dropped rather
    than passed through, since these optional slots must hold real dates.
    """
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", str(value).strip()) if value else None
    return match.group(1) if match else None


def build_brc_flag(value):
    """Return a boolean from an OSTI flag (true/false, Y/N), or None."""
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower() if value is not None else ""
    if text in ("true", "y", "yes", "1"):
        return True
    if text in ("false", "n", "no", "0"):
        return False
    return None


def build_brc_languages(languages, language=None):
    """Return the record's languages, falling back to the legacy field."""
    values = [str(v).strip() for v in _as_list(languages) or _as_list(language)]
    values = _dedupe([v for v in values if v])
    return values or None


def build_brc_value(
    site_ownership_code,
    doe_contract_number,
    contract_number,
    identifiers,
    organizations,
    sponsor_orgs,
    research_orgs,
):
    brc = _brc_from_text(site_ownership_code)
    if brc:
        return brc

    contract_candidates = []
    contract_candidates.extend(_contract_values(doe_contract_number))
    contract_candidates.extend(_contract_values(contract_number))

    for identifier in _as_list(identifiers):
        id_type = _attr(identifier, "type")
        id_value = _attr(identifier, "value")
        if id_type in {"CN_DOE", "CN"}:
            contract_candidates.extend(_contract_values(id_value))

    for org in _as_list(organizations):
        for identifier in _as_list(_attr(org, "identifiers")):
            id_type = _attr(identifier, "type")
            id_value = _attr(identifier, "value")
            if id_type in {"CN_DOE", "CN"}:
                contract_candidates.extend(_contract_values(id_value))

    for contract in contract_candidates:
        brc = BRC_CONTRACTS.get(contract)
        if brc:
            return brc

    for values in [research_orgs, sponsor_orgs, organizations]:
        for item in _as_list(values):
            brc = _brc_from_text(_attr(item, "name", item))
            if brc:
                return brc
    return None


def build_brc_bibliographic_citation(doi):
    normalized_doi = _normalize_doi(doi)
    return f"https://doi.org/{normalized_doi}" if normalized_doi else None


def _ror_curie(value):
    """Normalize a ROR ID (bare, ror: CURIE, or ror.org URL) to a ror: CURIE."""
    bare = _ror_bare(value)
    return f"ror:{bare}" if bare else None


def _ror_bare(value):
    """Normalize a ROR ID to the bare form OSTI uses (e.g. 02x0wxr53)."""
    if not value:
        return None
    text = str(value).strip()
    for prefix in ("https://ror.org/", "http://ror.org/", "ror.org/", "ror:"):
        if text.lower().startswith(prefix):
            text = text[len(prefix):]
            break
    return text.strip("/") or None


def _brc_organization(name, ror_id):
    """Build a BRCOrganization dict from a name and/or ROR ID, or None."""
    organization = {}
    if name:
        organization["organizationName"] = name
    ror_curie = _ror_curie(ror_id)
    if ror_curie:
        organization["ror_id"] = ror_curie
    return organization or None


def _apply_brc_affiliations(individual, person):
    """Copy all OSTI affiliations of a person onto a BRC individual.

    Every affiliation is kept, in order, in ``affiliations``. The deprecated
    ``affiliation`` field still receives the first affiliation name so that
    existing consumers keep working.
    """
    affiliations = []
    for affiliation in _as_list(_attr(person, "affiliations")):
        organization = _brc_organization(
            _attr(affiliation, "name"), _attr(affiliation, "ror_id")
        )
        if organization:
            affiliations.append(organization)
    if not affiliations:
        return
    individual["affiliations"] = affiliations
    for organization in affiliations:
        if organization.get("organizationName"):
            individual["affiliation"] = organization["organizationName"]
            break


def _osti_affiliations(individual):
    """Build OSTI affiliations from a BRC individual's affiliations.

    Falls back to the deprecated single ``affiliation`` name when
    ``affiliations`` is absent.
    """
    affiliations = []
    for organization in _as_list(_attr(individual, "affiliations")):
        affiliation = {}
        name = _attr(organization, "organizationName")
        if name:
            affiliation["name"] = name
        ror_bare = _ror_bare(_attr(organization, "ror_id"))
        if ror_bare:
            affiliation["ror_id"] = ror_bare
        if affiliation:
            affiliations.append(affiliation)
    if not affiliations:
        name = _attr(individual, "affiliation")
        if isinstance(name, str) and name.strip():
            affiliations.append({"name": name})
    return affiliations or None


def _person_keys(person):
    """Identity keys (ORCID, emails, lowercased name) used to match OSTI persons."""
    keys = set()
    orcid = _attr(person, "orcid")
    if orcid:
        keys.add(("orcid", str(orcid).rstrip("/").rsplit("/", 1)[-1].lower()))
    for email in _as_list(_attr(person, "email")):
        if email:
            keys.add(("email", str(email).strip().lower()))
    name = _full_name(
        _attr(person, "first_name"),
        _attr(person, "middle_name"),
        _attr(person, "last_name"),
    )
    if name:
        keys.add(("name", " ".join(name.lower().split())))
    return keys


def build_brc_creators(persons, authors):
    """Build ordered BRC creators from OSTI AUTHOR persons.

    Falls back to legacy author name strings when there are no AUTHOR
    persons. Organizational authors are handled separately by
    build_brc_organizational_creators.

    Author order follows the OSTI persons list. OSTI records carry no
    author-role metadata, so roles are assigned by position: the first
    author gets FirstAuthor and every other author gets ContributingAuthor.
    primaryContact goes to the author who matches an OSTI CONTACT person
    (by ORCID, email, or name), or to the first author when no CONTACT
    person matches.
    """
    contact_keys = set()
    for person in _as_list(persons):
        if _attr(person, "type") == "CONTACT":
            contact_keys |= _person_keys(person)

    creators = []
    contact_index = None
    for person in _as_list(persons):
        if _attr(person, "type") != "AUTHOR":
            continue
        name = _full_name(
            _attr(person, "first_name"),
            _attr(person, "middle_name"),
            _attr(person, "last_name"),
        )
        if not name:
            continue
        if contact_index is None and contact_keys & _person_keys(person):
            contact_index = len(creators)
        creator = {
            "name": name,
            "primaryContact": False,
            "individual_roles": [
                "FirstAuthor" if not creators else "ContributingAuthor"
            ],
        }
        email = _normalize_email(_attr(person, "email"))
        if email:
            creator["email"] = email
        orcid = _attr(person, "orcid")
        if orcid:
            creator["orcid"] = orcid
        _apply_brc_affiliations(creator, person)
        creators.append(creator)
    if creators:
        creators[contact_index or 0]["primaryContact"] = True
        return creators

    creators = []
    for author in _as_list(authors):
        name, affiliation_names, orcid = _parse_author_text(author)
        if not name:
            continue
        creator = {
            "name": name,
            "primaryContact": not creators,
            "individual_roles": [
                "FirstAuthor" if not creators else "ContributingAuthor"
            ],
        }
        if orcid:
            creator["orcid"] = orcid
        _apply_brc_affiliations(
            creator, {"affiliations": [{"name": n} for n in affiliation_names]}
        )
        creators.append(creator)
    return creators or None


# Legacy and public OSTI.GOV API author strings: "Last, First", optionally
# followed by "[affiliation; affiliation]" and "(ORCID:0000000179204708)".
# The ORCID label is sometimes missing: "(0000000212907262)".
_AUTHOR_TEXT_RE = re.compile(
    r"^(?P<name>[^\[\]]*?)\s*(?:\[(?P<affiliations>.*)\])?\s*"
    r"(?:\((?:ORCID:)?\s*(?P<orcid>[0-9]{4}-?[0-9]{4}-?[0-9]{4}-?[0-9]{3}[0-9Xx])\))?\s*$",
    re.DOTALL,
)


def _format_orcid(value):
    """Return an ORCID as an https://orcid.org/ URI, or None if malformed."""
    digits = re.sub(r"[^0-9Xx]", "", str(value or "")).upper()
    if not re.fullmatch(r"[0-9]{15}[0-9X]", digits):
        return None
    return "https://orcid.org/" + "-".join(digits[i:i + 4] for i in range(0, 16, 4))


def _clean_affiliation(text):
    """Tidy a public OSTI.GOV API affiliation, dropping empty address parts.

    "Harvard University , , 12 Oxford Street , , ," becomes
    "Harvard University, 12 Oxford Street".
    """
    parts = [" ".join(part.split()) for part in str(text).split(",")]
    return ", ".join(part for part in parts if part) or None


def _parse_author_text(text):
    """Split an OSTI author string into (name, affiliation names, ORCID URI).

    A string that does not follow the "name [affiliations] (ORCID)" pattern
    is kept whole as the name.
    """
    text = " ".join(str(text or "").split())
    if not text:
        return None, [], None
    match = _AUTHOR_TEXT_RE.match(text)
    if not match or not match.group("name").strip():
        return text, [], None
    affiliations = _dedupe(
        [
            name
            for name in (
                _clean_affiliation(part)
                for part in (match.group("affiliations") or "").split(";")
            )
            if name
        ]
    )
    return match.group("name").strip(), affiliations, _format_orcid(match.group("orcid"))


def build_brc_organizational_creators(organizations):
    """Build ordered BRC organizational creators from OSTI AUTHOR organizations."""
    org_creators = []
    for org in _as_list(organizations):
        if _attr(org, "type") != "AUTHOR":
            continue
        organization = _brc_organization(_attr(org, "name"), _attr(org, "ror_id"))
        if organization:
            org_creators.append(organization)
    return org_creators or None


def build_brc_contributors(persons, organizations):
    contributors = []
    for person in _as_list(persons):
        if _attr(person, "type") != "CONTRIBUTING":
            continue
        name = _full_name(
            _attr(person, "first_name"),
            _attr(person, "middle_name"),
            _attr(person, "last_name"),
        )
        if not name:
            continue
        contributor = {"name": name}
        email = _normalize_email(_attr(person, "email"))
        if email:
            contributor["email"] = email
        orcid = _attr(person, "orcid")
        if orcid:
            contributor["orcid"] = orcid
        contributor_type = _attr(person, "contributor_type")
        if contributor_type:
            contributor["contributorType"] = contributor_type
        _apply_brc_affiliations(contributor, person)
        contributors.append(contributor)
    if contributors:
        return contributors

    org_contributors = []
    for org in _as_list(organizations):
        if _attr(org, "type") == "CONTRIBUTING" and _attr(org, "name"):
            contributor = {"name": _attr(org, "name")}
            contributor_type = _attr(org, "contributor_type")
            if contributor_type:
                contributor["contributorType"] = contributor_type
            org_contributors.append(contributor)
    return org_contributors or None


def build_brc_funding(organizations, sponsor_orgs):
    funding = []
    for org in _as_list(organizations):
        if _attr(org, "type") != "SPONSOR":
            continue
        org_name = _attr(org, "name")
        if not org_name:
            continue
        funding_obj = {"fundingOrganization": {"organizationName": org_name}}
        ror_id = _attr(org, "ror_id")
        if ror_id:
            funding_obj["fundingOrganization"]["ror_id"] = ror_id
        for identifier in _as_list(_attr(org, "identifiers")):
            id_type = _attr(identifier, "type")
            id_value = _attr(identifier, "value")
            if not id_value:
                continue
            if id_type in {"CN_DOE", "CN_NONDOE", "AWARD_DOI"} and "awardNumber" not in funding_obj:
                funding_obj["awardNumber"] = id_value
            if id_type == "AWARD_DOI" and "awardURI" not in funding_obj:
                funding_obj["awardURI"] = f"doi:{id_value}"
        funding.append(funding_obj)
    if funding:
        return funding

    sponsor_names = [name for name in _as_list(sponsor_orgs) if name]
    if sponsor_names:
        return [
            {"fundingOrganization": {"organizationName": org_name}}
            for org_name in sponsor_names
        ]
    return None


def _encode_url(url):
    """Percent-encode characters that make a URL invalid, such as spaces."""
    return quote(str(url).strip(), safe=":/?#[]@!$&'()*+,;=%~")


def build_brc_dataset_url(site_url, links):
    """Build the BRC dataset_url (landing page) from an OSTI record.

    Uses site_url when given. Otherwise uses the record's links: legacy
    records give URL strings, and the first is used; the public OSTI.GOV API
    gives Link objects ({"rel": ..., "href": ...}), and the "citation" link
    (the OSTI.GOV landing page) is preferred over the first link.
    """
    if site_url:
        return _encode_url(site_url)
    urls = []
    for link in _as_list(links):
        if isinstance(link, str):
            url, rel = link, None
        else:
            url, rel = _attr(link, "href"), _attr(link, "rel")
        if url and str(url).strip():
            urls.append((rel, url))
    for rel, url in urls:
        if rel == "citation":
            return _encode_url(url)
    return _encode_url(urls[0][1]) if urls else None


# The public OSTI.GOV API packs DOE CODE links into availability as
# "|"-separated labeled parts, e.g. "Repository Link: https://...|||" or
# "||Landing Page: https://...|".
_REPOSITORY_LINK_RE = re.compile(r"Repository Link:\s*(\S+?)\s*(?:\||$)")


def build_brc_code_repository_url(availability):
    """Return the source code repository URL from an OSTI availability text."""
    match = _REPOSITORY_LINK_RE.search(str(availability or ""))
    return _encode_url(match.group(1)) if match else None


def build_brc_licenses(rights, product_type=None):
    """Return the software licenses from public OSTI.GOV API rights text.

    Only software records give licenses in rights; patents give the rights
    holder there instead, so other product types return None. Several
    licenses are separated by semicolons.
    """
    if _product_type_code(product_type) != "SW":
        return None
    values = [part.strip() for part in str(rights or "").split(";")]
    return _dedupe([v for v in values if v]) or None


# A page range, page number, or article number ("15195-15204", "p. 223-237",
# "e2024JF007855", "140874"), as opposed to a size ("23 p.", "79.17 MB").
_PAGING_RE = re.compile(r"^(?:pp?\.\s*)?\w*\d+(?:\s*-\s*\w*\d+)?$", re.IGNORECASE)
BRC_PRODUCT_SIZE_MAX_LENGTH = 50


def build_brc_product_size(product_size, format=None):
    """Build the BRC product_size from an OSTI record.

    Uses E-Link's product_size when given. Otherwise falls back to the
    public OSTI.GOV API's format field, but only when it is a size: format
    may instead hold a page range or article number, which is not a size.
    Values longer than the BRC limit of 50 characters are dropped.
    """
    text = build_brc_first_text(product_size)
    if not text:
        text = build_brc_first_text(format)
        if not text or _PAGING_RE.match(text):
            return None
    return text if len(text) <= BRC_PRODUCT_SIZE_MAX_LENGTH else None


def build_brc_first_text(*values):
    """Return the first non-blank value, with whitespace trimmed, or None."""
    for value in values:
        text = " ".join(str(value or "").split())
        if text:
            return text
    return None


# OSTI E-Link 2.0 product type codes and their names. The public OSTI.GOV
# API gives the name (e.g. "Journal Article") rather than the code, so both
# are accepted when reading OSTI records. Public API names seen so far:
# Journal Article, Dataset, Technical Report, Conference, Program Document,
# Thesis/Dissertation, Book, Other, "S&amp;T Accomplishment Report" (HTML
# escaped), and Software, which has no E-Link 2.0 code (DOE CODE entries)
# and becomes the BRC-only code SW.
OSTI_PRODUCT_TYPES = {
    "AR": "Accomplishment Report",
    "B": "Book",
    "CO": "Conference",
    "DA": "Dataset",
    "FS": "Factsheet",
    "JA": "Journal Article",
    "MI": "Miscellaneous",
    "OT": "Other",
    "P": "Patent",
    "PA": "Patent Application",
    "PD": "Program Document",
    "SM": "Software Manual",
    "TD": "Thesis/Dissertation",
    "TR": "Technical Report",
}

# Product types the BRC schema adds to OSTI's list. OSTI E-Link has no code
# for them: software is handled by the separate DOE CODE service. How to send
# these records onward is open work (issue #154).
BRC_ONLY_PRODUCT_TYPES = {
    "SW": "Software",
}

BRC_PRODUCT_TYPES = {**OSTI_PRODUCT_TYPES, **BRC_ONLY_PRODUCT_TYPES}

_PRODUCT_TYPE_ALIASES = {
    **{name.lower(): code for code, name in BRC_PRODUCT_TYPES.items()},
    "datasets": "DA",
    "s&t accomplishment report": "AR",
    "fact sheet": "FS",
    "thesis": "TD",
    "dissertation": "TD",
}

# A dataset is the default product type, matching the BRC schema, where a
# record with no product_type is a dataset.
DEFAULT_PRODUCT_TYPE = "DA"


def _product_type_code(value):
    """Return the OSTI product type code for a code or name, else None."""
    if value is None:
        return None
    text = html.unescape(str(value)).strip()
    if not text:
        return None
    if text.upper() in BRC_PRODUCT_TYPES:
        return text.upper()
    return _PRODUCT_TYPE_ALIASES.get(text.lower())


def build_brc_product_type(product_type, article_type=None):
    """Build the BRC product_type code from an OSTI product type.

    Accepts the OSTI code (``JA``) or name (``Journal Article``). A value
    that matches no known type becomes ``OT`` (Other), and
    build_brc_product_type_other keeps the original text. Older records
    may have only the deprecated article_type, which OSTI gives only to
    journal articles, so such a record is a journal article. Otherwise a
    missing value stays missing, which the BRC schema reads as a dataset.
    """
    if product_type is None or not str(product_type).strip():
        if article_type and str(article_type).strip():
            return "JA"
        return None
    return _product_type_code(product_type) or "OT"


def build_brc_product_type_other(product_type, product_type_other):
    """Build the BRC product_type_other text from an OSTI record.

    Keeps OSTI's product_type_other when given. Otherwise, when the product
    type was not recognized, or is Other (OT) with no further description
    (the public OSTI.GOV API gives none), the original product type text
    describes the type instead: the BRC schema requires product_type_other
    for OT.
    """
    if product_type_other and str(product_type_other).strip():
        return str(product_type_other).strip()
    text = html.unescape(str(product_type or "")).strip()
    if text:
        code = _product_type_code(text)
        if code is None or (code == "OT" and text.upper() != "OT"):
            return text
    return None


def build_osti_product_type(product_type):
    """Build the OSTI product_type code from a BRC record, defaulting to DA.

    BRC-only codes such as SW pass through unchanged rather than falling back
    to DA, so software is never sent to OSTI labeled as a dataset. How
    transmit-osti should handle SW records is open work (issue #154).
    """
    return _product_type_code(product_type) or DEFAULT_PRODUCT_TYPE


def build_brc_has_related_ids(
    identifiers,
    related_identifiers,
    identifier,
    other_identifiers,
    other_number,
    report_number,
    contract_numbers=None,
):
    """Build BRC has_related_ids from OSTI identifiers.

    contract_numbers holds the record's contract number fields. A legacy
    identifier value made up only of those contract numbers is skipped: the
    public OSTI.GOV API repeats them in identifier, and contract numbers
    are funding information, not related identifiers.
    """
    contracts = {
        part.strip().upper()
        for value in _as_list(contract_numbers)
        for part in str(value or "").split(";")
        if part.strip()
    }
    related_ids = []
    for item in _as_list(identifiers):
        item_type = _attr(item, "type")
        item_value = _attr(item, "value")
        if not item_value or str(item_value).lower() == "none":
            continue
        if item_type in {"CN_DOE", "CN_NONDOE", "CN"}:
            continue
        if item_type == "RN":
            related_ids.append(f"BIOPROJECT:{item_value}")
        elif item_type == "DOI":
            related_ids.append(f"doi:{item_value}")
        else:
            related_ids.append(str(item_value))

    for item in _as_list(related_identifiers):
        item_type = _attr(item, "type")
        item_value = _attr(item, "value")
        if not item_value or str(item_value).lower() == "none":
            continue
        item_value = str(item_value)
        if _is_taxon_identifier(item_value):
            # Taxon identifiers go to `species` (see build_brc_species).
            continue
        if item_type == "DOI":
            related_ids.append(f"doi:{item_value}")
        elif item_type in {"URL", "URI"} and "bioproject" in item_value.lower() and "?term=" in item_value:
            related_ids.append(f"BIOPROJECT:{item_value.split('?term=')[-1].split('&')[0]}")
        else:
            related_ids.append(item_value)

    for legacy_values in [identifier, other_identifiers, other_number, report_number]:
        for value in _as_list(legacy_values):
            if not value or str(value).lower() == "none":
                continue
            value = str(value)
            parts = {part.strip().upper() for part in value.split(";") if part.strip()}
            if contracts and parts <= contracts:
                continue
            related_ids.append(f"BIOPROJECT:{value}" if value.startswith("PRJNA") else value)

    return _dedupe(related_ids) or None


# Taxon identifiers recognised in OSTI related identifier values. OSTI has no
# taxonomy identifier type, so these usually arrive as URL, URI, or OTHER;
# the value is matched regardless of the declared type.
_NCBI_TAXON_PATTERNS = [
    # https://www.ncbi.nlm.nih.gov/taxonomy/38727
    # https://www.ncbi.nlm.nih.gov/datasets/taxonomy/38727/
    re.compile(r"ncbi\.nlm\.nih\.gov/(?:datasets/)?taxonomy/(\d+)\b", re.IGNORECASE),
    # https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?...&id=38727
    re.compile(r"ncbi\.nlm\.nih\.gov/Taxonomy/Browser/wwwtax\.cgi\?(?:.*&)?id=(\d+)\b", re.IGNORECASE),
    # http://purl.obolibrary.org/obo/NCBITaxon_38727
    re.compile(r"purl\.obolibrary\.org/obo/NCBITaxon_(\d+)\b", re.IGNORECASE),
    # NCBITaxon:38727, NCBI:txid38727, txid38727, taxid:38727
    re.compile(r"^\s*(?:NCBITaxon:|NCBI:txid|txid|taxid:)\s*(\d+)\s*$", re.IGNORECASE),
]
_GOLD_ID = r"(G[a-z]\d{7,})"
_GOLD_PATTERNS = [
    # https://gold.jgi.doe.gov/project?id=Gp0004954 (also organism, resolver, ...)
    re.compile(r"gold\.jgi\.doe\.gov/\w+\?(?:.*&)?id=" + _GOLD_ID + r"\b"),
    # GOLD:Gp0004954 or a bare Gp0004954
    re.compile(r"^\s*(?:GOLD:)?" + _GOLD_ID + r"\s*$", re.IGNORECASE),
]
_IMG_TAXON_PATTERNS = [
    # https://img.jgi.doe.gov/cgi-bin/m/main.cgi?section=TaxonDetail&...&taxon_oid=2515154000
    re.compile(r"img\.jgi\.doe\.gov/.*[?&]taxon_oid=(\d+)\b", re.IGNORECASE),
    # IMG.TAXON:2515154000
    re.compile(r"^\s*IMG\.TAXON:\s*(\d+)\s*$", re.IGNORECASE),
]

ORGANISMS_PATH = TRANSFORM_DIR / "organisms.yaml"
_organism_index = None

# "Genus epithet <more>", also "Genus x epithet <more>" for hybrids, e.g.
# "Zymomonas mobilis 2032". Used only as a last resort: the two-word prefix
# must itself be a known taxon, so "Sorghum genomics" is not an organism.
_BINOMIAL_PREFIX_RE = re.compile(r"^([A-Z][a-z]+\s+(?:[x×]\s+)?[A-Za-z][a-z-]+)\s+\S")


def _normalize_organism_name(name):
    return " ".join(str(name).replace("×", "x").split()).casefold()


def _load_organism_index():
    """Return (name -> entry, taxid -> entry, ambiguous name -> candidate taxids)
    from organisms.yaml."""
    global _organism_index
    if _organism_index is None:
        with ORGANISMS_PATH.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle) or {}
        by_name = {}
        by_taxid = {}
        ambiguous = {
            _normalize_organism_name(name): {int(taxid) for taxid in taxids or []}
            for name, taxids in (data.get("ambiguous_names") or {}).items()
        }
        # Curated entries first. Generated feed entries add synonyms but never
        # replace a curated scientific name.
        for entry in (data.get("organisms") or []) + (data.get("feed_organisms") or []):
            taxid = int(entry["ncbi_taxid"])
            record = by_taxid.setdefault(
                taxid, {"scientificName": entry["scientific_name"], "NCBITaxID": taxid}
            )
            for name in [entry["scientific_name"]] + list(entry.get("synonyms") or []):
                key = _normalize_organism_name(name)
                existing = by_name.get(key)
                if key in ambiguous or (existing and existing["NCBITaxID"] != taxid):
                    raise ValueError(
                        f"{ORGANISMS_PATH.name}: name '{name}' maps to more than one taxon"
                    )
                by_name[key] = record
        _organism_index = (by_name, by_taxid, ambiguous)
    return _organism_index


def _match_first(patterns, value):
    for pattern in patterns:
        match = pattern.search(value)
        if match:
            return match.group(1)
    return None


def _parse_taxon_identifier(value):
    """Classify one related identifier value as a taxon identifier.

    Returns ("ncbi", int), ("other", CURIE string), or None.
    """
    if not value:
        return None
    value = str(value)
    ncbi = _match_first(_NCBI_TAXON_PATTERNS, value)
    if ncbi:
        return ("ncbi", int(ncbi))
    gold = _match_first(_GOLD_PATTERNS, value)
    if gold:
        return ("other", f"GOLD:{gold[0].upper()}{gold[1:].lower()}")
    img = _match_first(_IMG_TAXON_PATTERNS, value)
    if img:
        return ("other", f"IMG.TAXON:{img}")
    return None


def _is_taxon_identifier(value):
    return _parse_taxon_identifier(value) is not None


def _resolve_organism_keyword(keyword):
    """Resolve one keyword to an organism.

    Returns ``(record, candidate_taxids)`` or ``None`` when the keyword is not
    an organism name. ``record`` has ``NCBITaxID`` only when the name maps to
    exactly one taxon; ``candidate_taxids`` holds every taxon the name could
    mean, so an identifier elsewhere in the record can settle an ambiguity.
    """
    by_name, _, ambiguous = _load_organism_index()
    keyword = " ".join(str(keyword).split())
    key = _normalize_organism_name(keyword)
    if key in ambiguous:
        hits = taxonomy.search_name(keyword) or ()
        return {"scientificName": keyword}, ambiguous[key] | {taxid for taxid, _ in hits}
    if key in by_name:
        record = dict(by_name[key])
        return record, {record["NCBITaxID"]}

    # All-caps keywords are acronyms (CBI, HSQC). NCBITaxon holds acronyms
    # as broad synonyms, and OLS cannot tell those from exact ones.
    if len(keyword) < 3 or not any(char.islower() for char in keyword):
        return None

    hits = taxonomy.search_name(keyword)
    if hits:
        taxids = {taxid for taxid, _ in hits}
        if len(taxids) == 1:
            taxid, label = hits[0]
            return {"scientificName": label or keyword, "NCBITaxID": taxid}, taxids
        return {"scientificName": keyword}, taxids

    match = _BINOMIAL_PREFIX_RE.match(keyword)
    if match:
        prefix = match.group(1)
        prefix_record = by_name.get(_normalize_organism_name(prefix))
        if prefix_record:
            candidates = {prefix_record["NCBITaxID"]}
        else:
            candidates = {taxid for taxid, _ in taxonomy.search_name(prefix) or ()}
        if candidates:
            return {"scientificName": keyword}, candidates
    return None


def build_brc_species(keywords, subjects, related_identifiers):
    """Build BRC Organism entries from OSTI related identifiers and keywords.

    NCBI Taxonomy identifiers (as URLs or CURIEs) in ``related_identifiers``
    each yield an organism, named from organisms.yaml or a taxonomy lookup.
    Keywords are resolved as described in organisms.yaml: a name that maps to
    one taxon gets its NCBITaxID, and an ambiguous or unmatched organism name
    is kept as a name alone, unless one of its possible taxa also appears as
    an identifier. Non-NCBI identifiers (GOLD, IMG) are attached to the
    organism when exactly one is found, and otherwise are emitted as separate
    organisms, since the record does not say which organism they belong to.
    """
    _, by_taxid, _ = _load_organism_index()
    organisms = {}
    named_only = {}
    other_ids = []

    for item in _as_list(related_identifiers):
        parsed = _parse_taxon_identifier(_attr(item, "value"))
        if parsed is None:
            continue
        kind, value = parsed
        if kind == "ncbi":
            if value not in organisms:
                record = dict(by_taxid.get(value) or {"NCBITaxID": value})
                if "scientificName" not in record:
                    label = taxonomy.label_for_taxid(value)
                    if label:
                        record = {"scientificName": label, "NCBITaxID": value}
                organisms[value] = record
        elif value not in other_ids:
            other_ids.append(value)

    identified = set(organisms)
    for keyword in build_brc_keywords(keywords, subjects) or []:
        resolved = _resolve_organism_keyword(keyword)
        if resolved is None:
            continue
        record, candidates = resolved
        if candidates & identified:
            continue
        taxid = record.get("NCBITaxID")
        if taxid is not None:
            organisms.setdefault(taxid, record)
        else:
            named_only.setdefault(_normalize_organism_name(record["scientificName"]), record)

    known_names = {
        _normalize_organism_name(record["scientificName"])
        for record in organisms.values()
        if record.get("scientificName")
    }
    species = list(organisms.values()) + [
        record for key, record in named_only.items() if key not in known_names
    ]
    if other_ids:
        if len(species) == 1:
            species[0]["taxon_ids"] = other_ids
        else:
            species.extend({"taxon_ids": [other_id]} for other_id in other_ids)
    return species or None


def build_osti_site_url(dataset_url, identifier):
    if dataset_url:
        return dataset_url
    if identifier and str(identifier).startswith("http") and "osti.gov/biblio/" not in str(identifier):
        return identifier
    return None


def build_osti_links(dataset_url, identifier):
    site_url = build_osti_site_url(dataset_url, identifier)
    return [site_url] if site_url else None


def build_osti_authors(creators):
    authors = [_attr(creator, "name") for creator in _as_list(creators) if _attr(creator, "name")]
    return authors or None


def build_osti_persons(creators, contributors):
    persons = []
    for creator in _as_list(creators):
        name = _attr(creator, "name")
        first_name, middle_name, last_name = _split_name(name)
        if not any([first_name, middle_name, last_name]):
            continue
        person = {"type": "AUTHOR"}
        if first_name:
            person["first_name"] = first_name
        if last_name:
            person["last_name"] = last_name
        if middle_name:
            person["middle_name"] = middle_name
        email = _attr(creator, "email")
        if email:
            person["email"] = [email]
        orcid = _attr(creator, "orcid")
        if orcid:
            person["orcid"] = orcid
        affiliations = _osti_affiliations(creator)
        if affiliations:
            person["affiliations"] = affiliations
        persons.append(person)

    for contributor in _as_list(contributors):
        name = _attr(contributor, "name")
        first_name, middle_name, last_name = _split_name(name)
        if not any([first_name, middle_name, last_name]):
            continue
        person = {"type": "CONTRIBUTING"}
        if first_name:
            person["first_name"] = first_name
        if last_name:
            person["last_name"] = last_name
        if middle_name:
            person["middle_name"] = middle_name
        email = _attr(contributor, "email")
        if email:
            person["email"] = [email]
        orcid = _attr(contributor, "orcid")
        if orcid:
            person["orcid"] = orcid
        affiliations = _osti_affiliations(contributor)
        if affiliations:
            person["affiliations"] = affiliations
        contributor_type = _attr(contributor, "contributorType")
        if contributor_type:
            person["contributor_type"] = contributor_type
        persons.append(person)
    return persons or None


def build_osti_organizations(funding, brc, organizational_creators=None):
    author_orgs = []
    for org_creator in _as_list(organizational_creators):
        name = _attr(org_creator, "organizationName")
        if not name:
            # OSTI requires a name for every organization.
            continue
        organization = {"type": "AUTHOR", "name": name}
        ror_bare = _ror_bare(_attr(org_creator, "ror_id"))
        if ror_bare:
            organization["ror_id"] = ror_bare
        author_orgs.append(organization)

    organizations = []
    for fund in _as_list(funding):
        funding_org = _attr(fund, "fundingOrganization")
        org_name = _attr(funding_org, "organizationName")
        if not org_name:
            continue
        organization = {"type": "SPONSOR", "name": org_name}
        ror_id = _attr(funding_org, "ror_id")
        if ror_id:
            organization["ror_id"] = str(ror_id).replace("ror:", "", 1)
        identifiers = []
        award_uri = _attr(fund, "awardURI")
        if award_uri and str(award_uri).startswith("doi:"):
            identifiers.append({"type": "AWARD_DOI", "value": str(award_uri).replace("doi:", "", 1)})
        award_number = _attr(fund, "awardNumber")
        if award_number:
            identifiers.append({"type": _osti_award_identifier_type(award_number), "value": award_number})
        if identifiers:
            organization["identifiers"] = identifiers
        organizations.append(organization)

    if not organizations:
        default_org = {
            "type": "SPONSOR",
            "name": "USDOE Office of Science (SC), Biological and Environmental Research (BER)",
        }
        contract_num = _brc_contract(brc)
        if contract_num:
            default_org["identifiers"] = [{"type": "CN_DOE", "value": contract_num}]
        organizations.append(default_org)

    research_org = _brc_research_org(brc)
    if research_org:
        organizations.append(research_org)
    organizations = author_orgs + organizations
    return organizations or None


def build_osti_sponsor_orgs(funding, brc):
    sponsor_orgs = [
        _attr(_attr(fund, "fundingOrganization"), "organizationName")
        for fund in _as_list(funding)
        if _attr(_attr(fund, "fundingOrganization"), "organizationName")
    ]
    if sponsor_orgs:
        return sponsor_orgs
    return ["USDOE Office of Science (SC), Biological and Environmental Research (BER)"] if brc else None


def build_osti_research_orgs(brc):
    research_org = _brc_research_org(brc)
    return [research_org["name"]] if research_org else None


def build_osti_identifiers(has_related_ids, identifier, brc):
    identifiers = []
    for related_id in _as_list(has_related_ids):
        if not isinstance(related_id, str) or not related_id or related_id.lower() == "none":
            continue
        if related_id.startswith("BIOPROJECT:"):
            identifiers.append({"type": "RN", "value": related_id.replace("BIOPROJECT:", "", 1)})
        elif not related_id.startswith("doi:"):
            identifiers.append({"type": "OTHER_ID", "value": related_id})

    if identifier and "osti.gov/biblio/" not in str(identifier):
        identifiers.append({"type": "OTHER_ID", "value": identifier})

    contract_num = _brc_contract(brc)
    if contract_num:
        identifiers.append({"type": "CN_DOE", "value": contract_num})
    return identifiers or None


def _osti_taxon_url(taxon_id):
    """Return a resolvable URL for a BRC taxon_ids CURIE, or None."""
    prefix, _, local_id = str(taxon_id).partition(":")
    if prefix == "GOLD" and local_id:
        return f"https://gold.jgi.doe.gov/resolver?id={local_id}"
    if prefix == "IMG.TAXON" and local_id:
        return (
            "https://img.jgi.doe.gov/cgi-bin/m/main.cgi"
            f"?section=TaxonDetail&page=taxonDetail&taxon_oid={local_id}"
        )
    return None


def build_osti_related_identifiers(has_related_ids, species=None):
    related_identifiers = []
    for related_id in _as_list(has_related_ids):
        if not isinstance(related_id, str):
            continue
        if related_id.startswith("doi:"):
            doi = related_id.replace("doi:", "", 1)
            if doi:
                related_identifiers.append({"type": "DOI", "relation": "References", "value": doi})
        elif related_id.startswith("BIOPROJECT:"):
            project_id = related_id.replace("BIOPROJECT:", "", 1)
            if project_id:
                related_identifiers.append(
                    {
                        "type": "URL",
                        "relation": "References",
                        "value": f"https://www.ncbi.nlm.nih.gov/bioproject/?term={project_id}",
                    }
                )

    # Species identifiers become URLs; OSTI has no taxonomy identifier type.
    # A species with a name but no identifier has nothing to write here.
    taxon_urls = []
    for organism in _as_list(species):
        taxid = _attr(organism, "NCBITaxID")
        if taxid:
            taxon_urls.append(f"https://www.ncbi.nlm.nih.gov/taxonomy/{int(taxid)}")
        for taxon_id in _as_list(_attr(organism, "taxon_ids")):
            url = _osti_taxon_url(taxon_id)
            if url:
                taxon_urls.append(url)
    related_identifiers.extend(
        {"type": "URL", "relation": "References", "value": url} for url in _dedupe(taxon_urls)
    )
    return related_identifiers or None


def _coordinate(value, limit):
    """Return value as a float within [-limit, limit], or None."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number or not -limit <= number <= limit:
        return None
    return number


def _geo_points(points):
    """Return (latitude, longitude) pairs, or None if any point is unusable."""
    parsed = []
    for point in _as_list(points):
        latitude = _coordinate(_attr(point, "latitude"), 90)
        longitude = _coordinate(_attr(point, "longitude"), 180)
        if latitude is None or longitude is None:
            return None
        parsed.append((latitude, longitude))
    return parsed or None


def _geolocation_shape(geolocation, type_slot):
    """Return (shape, points) for a geolocation, or None if it is unusable.

    The shape is taken from the geolocation's type when given, otherwise from
    the point count: one point is a POINT, two are a BOX (northwest and
    southeast corners), and three or more are a POLYGON. A polygon that does
    not end on its first point is closed by repeating that point. A
    geolocation with an unusable point, an unknown type, or a point count
    that does not fit its type is dropped rather than guessed at.
    """
    points = _geo_points(_attr(geolocation, "points"))
    if not points:
        return None
    shape = _attr(geolocation, type_slot)
    # Enum values may arrive as LinkML enum objects rather than strings.
    shape = getattr(shape, "code", shape)
    shape = str(getattr(shape, "text", shape)).upper() if shape else None
    if shape is None:
        shape = {1: "POINT", 2: "BOX"}.get(len(points), "POLYGON")
    if shape == "POLYGON" and len(points) >= 3 and points[0] != points[-1]:
        points = points + [points[0]]
    counts = {"POINT": (1, 1), "BOX": (2, 2), "POLYGON": (4, None)}
    if shape not in counts:
        return None
    fewest, most = counts[shape]
    if len(points) < fewest or (most is not None and len(points) > most):
        return None
    return shape, points


def _convert_geolocations(geolocations, source_type_slot, target_type_slot):
    """Copy shape, label, and coordinates between OSTI and BRC geolocations."""
    result = []
    for geolocation in _as_list(geolocations):
        shaped = _geolocation_shape(geolocation, source_type_slot)
        if not shaped:
            continue
        shape, points = shaped
        entry = {target_type_slot: shape}
        label = _attr(geolocation, "label")
        if label:
            entry["label"] = label
        entry["points"] = [{"latitude": lat, "longitude": lon} for lat, lon in points]
        result.append(entry)
    return result or None


def build_brc_geolocations(geolocations):
    """Build BRC geolocations from OSTI geolocations.

    OSTI has no accuracy or altitude values, so those slots stay empty.
    """
    return _convert_geolocations(geolocations, "type", "geolocation_type")


def build_osti_geolocations(geolocations):
    """Build OSTI geolocations from BRC geolocations.

    OSTI has no place for altitude or accuracy values, so they are dropped.
    """
    return _convert_geolocations(geolocations, "geolocation_type", "type")


def _register_transform_functions():
    eval_utils.FUNCTIONS.update(
        {
            "brc_contract": _brc_contract,
            "build_brc_date": build_brc_date,
            "build_brc_value": build_brc_value,
            "build_brc_bibliographic_citation": build_brc_bibliographic_citation,
            "build_brc_keywords": build_brc_keywords,
            "build_brc_topics": build_brc_topics,
            "build_osti_subject_category_codes": build_osti_subject_category_codes,
            "build_brc_creators": build_brc_creators,
            "build_brc_organizational_creators": build_brc_organizational_creators,
            "build_brc_contributors": build_brc_contributors,
            "build_brc_funding": build_brc_funding,
            "build_brc_dataset_url": build_brc_dataset_url,
            "build_brc_code_repository_url": build_brc_code_repository_url,
            "build_brc_licenses": build_brc_licenses,
            "build_brc_product_size": build_brc_product_size,
            "build_brc_first_text": build_brc_first_text,
            "build_brc_optional_date": build_brc_optional_date,
            "build_brc_flag": build_brc_flag,
            "build_brc_languages": build_brc_languages,
            "build_brc_product_type": build_brc_product_type,
            "build_brc_product_type_other": build_brc_product_type_other,
            "build_brc_has_related_ids": build_brc_has_related_ids,
            "build_brc_species": build_brc_species,
            "build_brc_geolocations": build_brc_geolocations,
            "build_osti_site_url": build_osti_site_url,
            "build_osti_links": build_osti_links,
            "build_osti_product_type": build_osti_product_type,
            "build_osti_authors": build_osti_authors,
            "build_osti_persons": build_osti_persons,
            "build_osti_organizations": build_osti_organizations,
            "build_osti_sponsor_orgs": build_osti_sponsor_orgs,
            "build_osti_research_orgs": build_osti_research_orgs,
            "build_osti_identifiers": build_osti_identifiers,
            "build_osti_related_identifiers": build_osti_related_identifiers,
            "build_osti_geolocations": build_osti_geolocations,
        }
    )


class TransformationError(ValueError):
    """Raised when an object transformation cannot be completed."""


def _osti_source_schemaview() -> SchemaView:
    """Load the OSTI schema for reading OSTI records in a transform.

    Record.links holds URL strings (legacy E-Link) or Link objects (public
    OSTI.GOV API), modeled as range Any with any_of. linkml-map cannot read
    object values of an Any slot, so here, and only here, links is given
    the range Link. linkml-map passes string values through unchanged
    whatever the range, so both forms reach build_brc_dataset_url.
    """
    sv = SchemaView(str(OSTI_SCHEMA_PATH))
    sv.schema.classes["Record"].attributes["links"].range = "Link"
    sv.set_modified()
    return sv


def set_up_transformer(tr_type: str) -> ObjectTransformer:
    """Instantiate the object transformer."""
    _register_transform_functions()
    obj_tr = ObjectTransformer(unrestricted_eval=True)
    if tr_type == "osti_to_brc":
        obj_tr.source_schemaview = _osti_source_schemaview()
        obj_tr.target_schemaview = SchemaView(str(BRC_SCHEMA_PATH))
        obj_tr.load_transformer_specification(OSTI_TO_BRC_TR_PATH)
    elif tr_type == "brc_to_osti":
        obj_tr.source_schemaview = SchemaView(str(BRC_SCHEMA_PATH))
        obj_tr.target_schemaview = SchemaView(str(OSTI_SCHEMA_PATH))
        obj_tr.load_transformer_specification(BRC_TO_OSTI_TR_PATH)
    return obj_tr


def do_transform(
    tr: ObjectTransformer,
    input_obj: dict,
    source_type: str,
) -> dict:
    """Perform the transformation."""
    # tr.index(input_obj, source_type)
    try:
        tr_obj = tr.map_object(input_obj, source_type)
    except ValueError as e:
        raise TransformationError(f"Error during transformation: {e}") from e
    return tr_obj
