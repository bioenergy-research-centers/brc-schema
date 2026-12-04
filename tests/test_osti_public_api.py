"""Tests for records from the public OSTI.GOV API (issue #168).

The fixture holds six records exactly as https://www.osti.gov/api/v1/records
returned them on 2026-12-03: a JBEI journal article, a JBEI DOE CODE
software record, a GLBRC dataset, a technical report, a patent, and a
record of product type "Other".
"""

import json
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner
from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin
from linkml.validator.report import Severity
from linkml_runtime import SchemaView

from brc_schema.cli import main
from brc_schema.transform import (
    _parse_author_text,
    build_brc_code_repository_url,
    build_brc_creators,
    build_brc_dataset_url,
    build_brc_has_related_ids,
    build_brc_licenses,
    build_brc_product_size,
    build_brc_product_type_other,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "src" / "brc_schema" / "schema"
OSTI_SCHEMA_PATH = SCHEMA_DIR / "osti_schema.yaml"
BRC_SCHEMA_PATH = SCHEMA_DIR / "brc_schema.yaml"
FIXTURE = ROOT / "tests" / "fixtures" / "osti_public_records.json"


def _errors(schema_path, instance, target_class):
    validator = Validator(
        schema=str(schema_path),
        validation_plugins=[JsonschemaValidationPlugin(closed=True)],
    )
    report = validator.validate(instance, target_class=target_class)
    return [
        r.message for r in report.results
        if r.severity in (Severity.ERROR, Severity.FATAL)
    ]


@pytest.fixture(scope="module")
def transformed(tmp_path_factory):
    """The fixture transformed with osti_to_brc, keyed by OSTI ID."""
    tmp_path = tmp_path_factory.mktemp("public")
    # Copy the fixture: transform writes a YAML copy next to JSON input.
    input_file = tmp_path / FIXTURE.name
    shutil.copy(FIXTURE, input_file)
    output_file = tmp_path / "brc.json"
    result = CliRunner().invoke(
        main,
        ["transform", "-T", "osti_to_brc", "-o", str(output_file), str(input_file)],
    )
    assert result.exit_code == 0, result.output
    collection = json.loads(output_file.read_text())
    records = json.loads(FIXTURE.read_text())["records"]
    datasets = collection["datasets"]
    assert len(datasets) == len(records)
    return collection, {r["osti_id"]: d for r, d in zip(records, datasets)}


# Fields seen only in public OSTI.GOV API records (in ~1,600 records sampled
# across product types on 2026-12-03, and in the API documentation).
PUBLIC_API_ONLY_FIELDS = {
    "application_number",
    "assignee",
    "contributing_org",
    "doe_code_id",
    "format",
    "journal_sunset_date",
    "nondoe_contract_number",
    "nsa_number",
    "patent_number",
    "rights",
    "sbir_sttr_flag",
    "sbir_sttr_release_date",
    "software_project_type",
}


def test_osti_schema_defines_every_public_api_field():
    """An undefined field stops the transform, so every field needs a slot."""
    sv = SchemaView(str(OSTI_SCHEMA_PATH))
    slot_names = {slot.name for slot in sv.class_induced_slots("Record")}
    assert PUBLIC_API_ONLY_FIELDS <= slot_names, PUBLIC_API_ONLY_FIELDS - slot_names
    for record in json.loads(FIXTURE.read_text())["records"]:
        assert set(record) <= slot_names, set(record) - slot_names


def test_osti_schema_accepts_link_strings_and_objects():
    record = {
        "osti_id": 1,
        "title": "Links",
        "publication_date": "2024-01-01",
        "access_limitations": ["UNL"],
        "links": [
            "https://www.osti.gov/servlets/purl/1",
            {"rel": "citation", "href": "https://www.osti.gov/biblio/1"},
        ],
    }
    assert _errors(OSTI_SCHEMA_PATH, {"records": [record]}, "records") == []

    record["links"] = [{"rel": "citation", "url": "https://www.osti.gov/biblio/1"}]
    assert _errors(OSTI_SCHEMA_PATH, {"records": [record]}, "records")


def test_osti_schema_has_elink_2_16_additions():
    sv = SchemaView(str(OSTI_SCHEMA_PATH))
    assert sv.schema.version == "2.16.0"
    contributor_types = sv.get_enum("ContributorType").permissible_values
    assert {"Researcher", "ResearchGroup"} <= set(contributor_types)
    record_slots = {slot.name for slot in sv.class_induced_slots("Record")}
    assert {"cui_rel_to", "cui_display_only"} <= record_slots


def test_public_journal_article(transformed):
    _, by_id = transformed
    dataset = by_id["3895819"]
    assert dataset["brc"] == "JBEI"
    assert dataset["product_type"] == "JA"
    assert dataset["dataset_url"] == "https://www.osti.gov/biblio/3895819"
    assert dataset["identifier"] == "https://www.osti.gov/biblio/3895819"
    # format is a page range here ("p. 3712-3726"), not a size.
    assert "product_size" not in dataset
    # identifier repeats the contract number, which is not a related ID.
    assert dataset["has_related_ids"] == ["Journal ID: ISSN 2161-5063"]
    first = dataset["creator"][0]
    assert first["name"] == "Keiser, Leah S."
    assert first["orcid"] == "https://orcid.org/0009-0005-1098-655X"
    assert [a["organizationName"] for a in first["affiliations"]] == [
        "Joint BioEnergy Institute (JBEI), Emeryville, CA (United States)",
        "University of California, Berkeley, CA (United States)",
        "Lawrence Berkeley National Laboratory (LBNL), Berkeley, CA (United States)",
    ]
    assert first["primaryContact"] is True
    assert first["individual_roles"] == ["FirstAuthor"]


def test_public_software_record(transformed):
    _, by_id = transformed
    dataset = by_id["code-167404"]
    assert dataset["brc"] == "JBEI"
    assert dataset["product_type"] == "SW"
    assert dataset["identifier"] == "https://www.osti.gov/biblio/code-167404"
    assert dataset["dataset_url"] == "https://www.osti.gov/biblio/code-167404"
    assert dataset["code_repository_url"] == "https://github.com/shih-lab/ADhunter"
    assert dataset["licenses"] == ['BSD 3-clause "New" or "Revised" License']


def test_public_dataset_and_report_sizes(transformed):
    _, by_id = transformed
    assert by_id["3992022"]["brc"] == "GLBRC"
    assert by_id["3992022"]["product_type"] == "DA"
    assert by_id["3992022"]["product_size"] == "26912 bytes"
    assert by_id["17430000"]["product_type"] == "TR"
    assert by_id["17430000"]["product_size"] == "8 p."


def test_public_patent(transformed):
    _, by_id = transformed
    dataset = by_id["2542549"]
    assert dataset["product_type"] == "P"
    assert dataset["patent_assignee"] == "UT-Battelle, LLC (Oak Ridge, TN)"
    # A patent's rights field names the rights holder, not a license.
    assert "licenses" not in dataset


def test_public_other_product_type(transformed):
    _, by_id = transformed
    dataset = by_id["3394958"]
    assert dataset["product_type"] == "OT"
    assert dataset["product_type_other"] == "Other"


def test_public_brc_records_validate(transformed):
    """Records with a BRC validate against the BRC schema.

    The other three are not BRC work, so they have no brc value, which the
    BRC schema requires.
    """
    collection, _ = transformed
    brc_datasets = [d for d in collection["datasets"] if d.get("brc")]
    assert len(brc_datasets) == 3
    instance = {
        "schema_version": collection["schema_version"],
        "datasets": brc_datasets,
    }
    assert _errors(BRC_SCHEMA_PATH, instance, "DatasetCollection") == []


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Smith, John", ("Smith, John", [], None)),
        (
            "Hartnett, Alaina C. [Harvard University , , 12 Oxford Street , , ,] "
            "(ORCID:0000000179204708)",
            (
                "Hartnett, Alaina C.",
                ["Harvard University, 12 Oxford Street"],
                "https://orcid.org/0000-0001-7920-4708",
            ),
        ),
        (
            # The ORCID label is sometimes missing.
            "Stump, Benjamin [Oak Ridge National Laboratory (ORNL), Oak Ridge, "
            "TN (United States)] (0000000212907262)",
            (
                "Stump, Benjamin",
                ["Oak Ridge National Laboratory (ORNL), Oak Ridge, TN (United States)"],
                "https://orcid.org/0000-0002-1290-7262",
            ),
        ),
        (
            "Brandizzi, Federica [Great Lakes Bioenergy Research Center,\n"
            "Michigan State University; MSU-DOE Plant Research Laboratory] "
            "(ORCID:000000030580888X)",
            (
                "Brandizzi, Federica",
                [
                    "Great Lakes Bioenergy Research Center, Michigan State University",
                    "MSU-DOE Plant Research Laboratory",
                ],
                "https://orcid.org/0000-0003-0580-888X",
            ),
        ),
        # A nickname in parentheses is part of the name, not an ORCID.
        ("Wang, Mengyuan (Mary)", ("Wang, Mengyuan (Mary)", [], None)),
    ],
)
def test_parse_author_text(text, expected):
    assert _parse_author_text(text) == expected


def test_build_brc_creators_from_author_strings():
    creators = build_brc_creators(
        None,
        ["Doe, Jane [Joint BioEnergy Institute (JBEI)] (ORCID:0000000179204708)", "Roe, Rich"],
    )
    assert creators == [
        {
            "name": "Doe, Jane",
            "primaryContact": True,
            "individual_roles": ["FirstAuthor"],
            "orcid": "https://orcid.org/0000-0001-7920-4708",
            "affiliations": [{"organizationName": "Joint BioEnergy Institute (JBEI)"}],
            "affiliation": "Joint BioEnergy Institute (JBEI)",
        },
        {
            "name": "Roe, Rich",
            "primaryContact": False,
            "individual_roles": ["ContributingAuthor"],
        },
    ]


def test_build_brc_dataset_url_from_link_objects():
    links = [
        {"rel": "fulltext", "href": "https://www.osti.gov/servlets/purl/1"},
        {"rel": "citation", "href": "https://www.osti.gov/biblio/1"},
    ]
    assert build_brc_dataset_url(None, links) == "https://www.osti.gov/biblio/1"
    # Without a citation link, the first link is used.
    assert build_brc_dataset_url(None, links[:1]) == "https://www.osti.gov/servlets/purl/1"
    assert build_brc_dataset_url("https://example.org/data", links) == "https://example.org/data"
    assert build_brc_dataset_url(None, [{"rel": "citation"}]) is None


def test_build_brc_code_repository_url():
    assert build_brc_code_repository_url(
        "Repository Link: https://github.com/JBEI/RetroTide|||"
    ) == "https://github.com/JBEI/RetroTide"
    assert build_brc_code_repository_url(
        "||Landing Page: https://huggingface.co/DOEJGI/GenomeOcean-Sentinel|"
    ) is None
    assert build_brc_code_repository_url("External/unlimited") is None
    assert build_brc_code_repository_url(None) is None


def test_build_brc_licenses():
    assert build_brc_licenses(
        'BSD 3-clause "New" or "Revised" License; GNU General Public License v3.0',
        "Software",
    ) == ['BSD 3-clause "New" or "Revised" License', "GNU General Public License v3.0"]
    assert build_brc_licenses("UT-Battelle, LLC (Oak Ridge, TN)", "Patent") is None
    assert build_brc_licenses(None, "Software") is None


@pytest.mark.parametrize(
    "product_size, format, expected",
    [
        (None, "23 p.", "23 p."),
        (None, "79.17 MB", "79.17 MB"),
        (None, "15195-15204", None),
        (None, "p. 223-237", None),
        (None, "e2024JF007855", None),
        (None, "140874", None),
        ("227 pages", "15195-15204", "227 pages"),
        (None, "x" * 51, None),
        (None, None, None),
    ],
)
def test_build_brc_product_size(product_size, format, expected):
    assert build_brc_product_size(product_size, format) == expected


def test_build_brc_has_related_ids_skips_contract_numbers():
    assert build_brc_has_related_ids(
        None, None,
        "AC02-05CH11231; SC0017619",
        None,
        "Journal ID: ISSN 1932-7447",
        "LBNL-12345",
        ["AC02-05CH11231; SC0017619", "AC02-05CH11231; SC0017619", None],
    ) == ["Journal ID: ISSN 1932-7447", "LBNL-12345"]
    # Without contract numbers, identifier values are kept as before.
    assert build_brc_has_related_ids(None, None, "LEG-1", None, None, None) == ["LEG-1"]


def test_build_brc_product_type_other_for_bare_other():
    assert build_brc_product_type_other("Other", None) == "Other"
    assert build_brc_product_type_other("Multimedia", None) == "Multimedia"
    # A bare code says nothing more than product_type itself.
    assert build_brc_product_type_other("OT", None) is None
