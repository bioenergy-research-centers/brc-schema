# Auto generated from brc_schema.yaml by pythongen.py version: 0.0.1
# Generation date: 2026-12-03T16:20:28
# Schema: brc_schema
#
# id: https://w3id.org/brc/brc_schema
# description: This schema defines the structure for biomolecular and -omics datasets, and for related publications, capturing essential metadata including investigators, affiliations, data citation, organism details, analysis type, and more. These are datasets and publications from the Bioenergy Research Centers (BRCs), including CABBI, CBI, GLBRC, and JBEI. CBI datasets may include legacy data produced by the BioEnergy Science Center (BESC), the predecessor project to CBI.
# license: https://creativecommons.org/publicdomain/zero/1.0/

import dataclasses
import re
from dataclasses import dataclass
from datetime import (
    date,
    datetime,
    time
)
from typing import (
    Any,
    ClassVar,
    Dict,
    List,
    Optional,
    Union
)

from jsonasobj2 import (
    JsonObj,
    as_dict
)
from linkml_runtime.linkml_model.meta import (
    EnumDefinition,
    PermissibleValue,
    PvFormulaOptions
)
from linkml_runtime.utils.curienamespace import CurieNamespace
from linkml_runtime.utils.enumerations import EnumDefinitionImpl
from linkml_runtime.utils.formatutils import (
    camelcase,
    sfx,
    underscore
)
from linkml_runtime.utils.metamodelcore import (
    bnode,
    empty_dict,
    empty_list
)
from linkml_runtime.utils.slot import Slot
from linkml_runtime.utils.yamlutils import (
    YAMLRoot,
    extended_float,
    extended_int,
    extended_str
)
from rdflib import (
    Namespace,
    URIRef
)

from linkml_runtime.linkml_model.types import Boolean, Date, Datetime, Float, Integer, String, Uri, Uriorcurie
from linkml_runtime.utils.metamodelcore import Bool, URI, URIorCURIE, XSDDate, XSDDateTime

metamodel_version = "1.7.0"
version = "0.2.4"

# Namespaces
BERVO = CurieNamespace('BERVO', 'https://w3id.org/bervo/BERVO_')
BIOPROJECT = CurieNamespace('BIOPROJECT', 'https://www.ncbi.nlm.nih.gov/bioproject/?term=')
BIOSAMPLE = CurieNamespace('BIOSAMPLE', 'http://www.ncbi.nlm.nih.gov/biosample?term=')
CHEBI = CurieNamespace('CHEBI', 'http://purl.obolibrary.org/obo/CHEBI_')
ECTO = CurieNamespace('ECTO', 'http://purl.obolibrary.org/obo/ECTO_')
ENVO = CurieNamespace('ENVO', 'http://purl.obolibrary.org/obo/ENVO_')
ERO = CurieNamespace('ERO', 'http://purl.obolibrary.org/obo/ERO_')
GO = CurieNamespace('GO', 'http://purl.obolibrary.org/obo/GO_')
GOLD = CurieNamespace('GOLD', 'https://gold.jgi.doe.gov/resolver?id=')
IAO = CurieNamespace('IAO', 'http://purl.obolibrary.org/obo/IAO_')
IMG_TAXON = CurieNamespace('IMG_TAXON', 'https://img.jgi.doe.gov/cgi-bin/m/main.cgi?section=TaxonDetail&page=taxonDetail&taxon_oid=')
INSDC_SRA = CurieNamespace('INSDC_SRA', 'https://www.ncbi.nlm.nih.gov/sra/')
MI = CurieNamespace('MI', 'http://purl.obolibrary.org/obo/MI_')
NCBITAXON = CurieNamespace('NCBITaxon', 'http://purl.obolibrary.org/obo/NCBITaxon_')
NCIT = CurieNamespace('NCIT', 'http://purl.obolibrary.org/obo/NCIT_')
OBI = CurieNamespace('OBI', 'http://purl.obolibrary.org/obo/OBI_')
PATO = CurieNamespace('PATO', 'http://purl.obolibrary.org/obo/PATO_')
PO = CurieNamespace('PO', 'http://purl.obolibrary.org/obo/PO_')
SIO = CurieNamespace('SIO', 'http://identifiers.org/sio/')
UO = CurieNamespace('UO', 'http://purl.obolibrary.org/obo/UO_')
XCO = CurieNamespace('XCO', 'http://purl.obolibrary.org/obo/XCO_')
BALD = CurieNamespace('bald', 'https://www.opengis.net/def/binary-array-ld/')
BIBO = CurieNamespace('bibo', 'http://purl.org/ontology/bibo/')
BRC = CurieNamespace('brc', 'https://w3id.org/brc/')
CABBI = CurieNamespace('cabbi', 'https://cabbitools.igb.illinois.edu/brc/')
CBI = CurieNamespace('cbi', 'https://fair.ornl.gov/CBI/')
DCAT = CurieNamespace('dcat', 'http://www.w3.org/ns/dcat#')
DCTERMS = CurieNamespace('dcterms', 'http://purl.org/dc/terms/')
DWC = CurieNamespace('dwc', 'http://rs.tdwg.org/dwc/terms/')
EDAM = CurieNamespace('edam', 'http://edamontology.org/')
GLBRC = CurieNamespace('glbrc', 'https://fair-data.glbrc.org/')
JBEI = CurieNamespace('jbei', 'https://hello.bioenergy.org/JBEI/')
LINKML = CurieNamespace('linkml', 'https://w3id.org/linkml/')
OSLC = CurieNamespace('oslc', 'http://open-services.net/ns/core#')
OSTI = CurieNamespace('osti', 'https://www.osti.gov/biblio/')
PAV = CurieNamespace('pav', 'http://purl.org/pav/')
PROV = CurieNamespace('prov', 'http://www.w3.org/ns/prov#')
RDFS = CurieNamespace('rdfs', 'http://www.w3.org/2000/01/rdf-schema#')
ROR = CurieNamespace('ror', 'https://ror.org/')
SCHEMA = CurieNamespace('schema', 'http://schema.org/')
SKOS = CurieNamespace('skos', 'http://www.w3.org/2004/02/skos/core#')
VOID = CurieNamespace('void', 'http://rdfs.org/ns/void#')
WIKIDATA = CurieNamespace('wikidata', 'https://www.wikidata.org/wiki/')
XSD = CurieNamespace('xsd', 'http://www.w3.org/2001/XMLSchema#')
DEFAULT_ = BRC


# Types
class RorIdentifier(Uriorcurie):
    """ Identifier from Research Organization Registry. """
    type_class_uri = XSD["anyURI"]
    type_class_curie = "xsd:anyURI"
    type_name = "ror_identifier"
    type_model_uri = BRC.RorIdentifier


class WikidataIdentifier(Uriorcurie):
    """ Identifier from Wikidata open knowledge base. """
    type_class_uri = XSD["anyURI"]
    type_class_curie = "xsd:anyURI"
    type_name = "wikidata_identifier"
    type_model_uri = BRC.WikidataIdentifier


# Class references
class OntologyAnnotationTermId(URIorCURIE):
    pass


@dataclass(repr=False)
class DatasetCollection(YAMLRoot):
    """
    Container class for defining a collection of research products: datasets and publications. The class and its
    datasets slot keep their historical names for compatibility with existing data feeds.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["DatasetCollection"]
    class_class_curie: ClassVar[str] = "brc:DatasetCollection"
    class_name: ClassVar[str] = "DatasetCollection"
    class_model_uri: ClassVar[URIRef] = BRC.DatasetCollection

    datasets: Optional[Union[Union[dict, "Dataset"], list[Union[dict, "Dataset"]]]] = empty_list()
    schema_version: Optional[str] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        self._normalize_inlined_as_list(slot_name="datasets", slot_type=Dataset, key_name="title", keyed=False)

        if self.schema_version is not None and not isinstance(self.schema_version, str):
            self.schema_version = str(self.schema_version)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Dataset(YAMLRoot):
    """
    A research product from a Bioenergy Research Center, with its metadata. Most are datasets: bodies of structured
    information describing some topic or topics of interest. A record may instead describe a publication, such as a
    journal article, report, or thesis, or software (code). As in an OSTI E-Link 2.0 record, the product_type slot
    tells them apart: a record with no product_type, or with product_type DA, is a dataset; SW is software; and any
    other product_type is a publication or other non-dataset product. The class keeps the name Dataset for
    compatibility with existing data feeds.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = SCHEMA["Dataset"]
    class_class_curie: ClassVar[str] = "schema:Dataset"
    class_name: ClassVar[str] = "Dataset"
    class_model_uri: ClassVar[URIRef] = BRC.Dataset

    title: str = None
    date: Union[str, XSDDate] = None
    brc: Union[str, "BRCEnum"] = None
    identifier: str = None
    topic: Union[Union[str, "DatasetTopicEnum"], list[Union[str, "DatasetTopicEnum"]]] = None
    id: Optional[Union[str, URIorCURIE]] = None
    active: Optional[Union[bool, Bool]] = True
    alert: Optional[Union[bool, Bool]] = False
    creator: Optional[Union[Union[dict, "Individual"], list[Union[dict, "Individual"]]]] = empty_list()
    organizational_creators: Optional[Union[Union[dict, "BRCOrganization"], list[Union[dict, "BRCOrganization"]]]] = empty_list()
    contributors: Optional[Union[Union[dict, "Contributor"], list[Union[dict, "Contributor"]]]] = empty_list()
    additional_brcs: Optional[Union[Union[str, "BRCEnum"], list[Union[str, "BRCEnum"]]]] = empty_list()
    repository: Optional[Union[str, "RepositoryEnum"]] = None
    bibliographicCitation: Optional[Union[str, URI]] = None
    product_type: Optional[Union[str, "ProductTypeEnum"]] = 'DA'
    product_type_other: Optional[str] = None
    has_related_ids: Optional[Union[Union[str, URIorCURIE], list[Union[str, URIorCURIE]]]] = empty_list()
    species: Optional[Union[Union[dict, "Organism"], list[Union[dict, "Organism"]]]] = empty_list()
    plasmid_features: Optional[Union[Union[dict, "Plasmid"], list[Union[dict, "Plasmid"]]]] = empty_list()
    analysisType: Optional[str] = "not specified"
    datasetType: Optional[Union[str, "DatasetTypeCodes"]] = None
    theme: Optional[Union[Union[str, "DatasetThemeEnum"], list[Union[str, "DatasetThemeEnum"]]]] = empty_list()
    category: Optional[Union[str, list[str]]] = empty_list()
    description: Optional[str] = None
    abstract: Optional[str] = None
    relatedItem: Optional[Union[Union[dict, "RelatedItem"], list[Union[dict, "RelatedItem"]]]] = empty_list()
    keywords: Optional[Union[str, list[str]]] = empty_list()
    ontology_annotations: Optional[Union[dict[Union[str, OntologyAnnotationTermId], Union[dict, "OntologyAnnotation"]], list[Union[dict, "OntologyAnnotation"]]]] = empty_dict()
    datasetName: Optional[str] = None
    funding: Optional[Union[Union[dict, "Funding"], list[Union[dict, "Funding"]]]] = empty_list()
    dataset_url: Optional[Union[str, URI]] = None
    issue: Optional[str] = None
    journal_license_url: Optional[str] = None
    journal_name: Optional[str] = None
    journal_open_access_flag: Optional[str] = None
    journal_type: Optional[str] = None
    journal_issn: Optional[str] = None
    volume: Optional[str] = None
    publication_date_text: Optional[str] = None
    publisher_information: Optional[str] = None
    country_publication_code: Optional[str] = None
    country_publication: Optional[str] = None
    conference_information: Optional[str] = None
    conference_type: Optional[str] = None
    conference_title: Optional[str] = None
    conference_location: Optional[str] = None
    conference_date: Optional[str] = None
    peer_reviewed_flag: Optional[Union[bool, Bool]] = None
    edition: Optional[str] = None
    product_size: Optional[str] = None
    languages: Optional[Union[str, list[str]]] = empty_list()
    patent_assignee: Optional[str] = None
    patent_file_date: Optional[Union[str, XSDDate]] = None
    patent_priority_date: Optional[Union[str, XSDDate]] = None
    code_repository_url: Optional[Union[str, URI]] = None
    programming_languages: Optional[Union[str, list[str]]] = empty_list()
    licenses: Optional[Union[str, list[str]]] = empty_list()
    software_version: Optional[str] = None
    media: Optional[Union[Union[dict, "MediaSet"], list[Union[dict, "MediaSet"]]]] = empty_list()
    geolocations: Optional[Union[Union[dict, "Geolocation"], list[Union[dict, "Geolocation"]]]] = empty_list()

    def __post_init__(self, *_: str, **kwargs: Any):
        if self._is_empty(self.title):
            self.MissingRequiredField("title")
        if not isinstance(self.title, str):
            self.title = str(self.title)

        if self._is_empty(self.date):
            self.MissingRequiredField("date")
        if not isinstance(self.date, XSDDate):
            self.date = XSDDate(self.date)

        if self._is_empty(self.brc):
            self.MissingRequiredField("brc")
        if not isinstance(self.brc, BRCEnum):
            self.brc = BRCEnum(self.brc)

        if self._is_empty(self.identifier):
            self.MissingRequiredField("identifier")
        if not isinstance(self.identifier, str):
            self.identifier = str(self.identifier)

        if self._is_empty(self.topic):
            self.MissingRequiredField("topic")
        if not isinstance(self.topic, list):
            self.topic = [self.topic] if self.topic is not None else []
        self.topic = [v if isinstance(v, DatasetTopicEnum) else DatasetTopicEnum(v) for v in self.topic]

        if self.id is not None and not isinstance(self.id, URIorCURIE):
            self.id = URIorCURIE(self.id)

        if self.active is not None and not isinstance(self.active, Bool):
            self.active = Bool(self.active)

        if self.alert is not None and not isinstance(self.alert, Bool):
            self.alert = Bool(self.alert)

        if not isinstance(self.creator, list):
            self.creator = [self.creator] if self.creator is not None else []
        self.creator = [v if isinstance(v, Individual) else Individual(**as_dict(v)) for v in self.creator]

        if not isinstance(self.organizational_creators, list):
            self.organizational_creators = [self.organizational_creators] if self.organizational_creators is not None else []
        self.organizational_creators = [v if isinstance(v, BRCOrganization) else BRCOrganization(**as_dict(v)) for v in self.organizational_creators]

        if not isinstance(self.contributors, list):
            self.contributors = [self.contributors] if self.contributors is not None else []
        self.contributors = [v if isinstance(v, Contributor) else Contributor(**as_dict(v)) for v in self.contributors]

        if not isinstance(self.additional_brcs, list):
            self.additional_brcs = [self.additional_brcs] if self.additional_brcs is not None else []
        self.additional_brcs = [v if isinstance(v, BRCEnum) else BRCEnum(v) for v in self.additional_brcs]

        if self.repository is not None and not isinstance(self.repository, RepositoryEnum):
            self.repository = RepositoryEnum(self.repository)

        if self.bibliographicCitation is not None and not isinstance(self.bibliographicCitation, URI):
            self.bibliographicCitation = URI(self.bibliographicCitation)

        if self.product_type is not None and not isinstance(self.product_type, ProductTypeEnum):
            self.product_type = ProductTypeEnum(self.product_type)

        if self.product_type_other is not None and not isinstance(self.product_type_other, str):
            self.product_type_other = str(self.product_type_other)

        if not isinstance(self.has_related_ids, list):
            self.has_related_ids = [self.has_related_ids] if self.has_related_ids is not None else []
        self.has_related_ids = [v if isinstance(v, URIorCURIE) else URIorCURIE(v) for v in self.has_related_ids]

        if not isinstance(self.species, list):
            self.species = [self.species] if self.species is not None else []
        self.species = [v if isinstance(v, Organism) else Organism(**as_dict(v)) for v in self.species]

        if not isinstance(self.plasmid_features, list):
            self.plasmid_features = [self.plasmid_features] if self.plasmid_features is not None else []
        self.plasmid_features = [v if isinstance(v, Plasmid) else Plasmid(**as_dict(v)) for v in self.plasmid_features]

        if self.analysisType is not None and not isinstance(self.analysisType, str):
            self.analysisType = str(self.analysisType)

        if self.datasetType is not None and not isinstance(self.datasetType, DatasetTypeCodes):
            self.datasetType = DatasetTypeCodes(self.datasetType)

        if not isinstance(self.theme, list):
            self.theme = [self.theme] if self.theme is not None else []
        self.theme = [v if isinstance(v, DatasetThemeEnum) else DatasetThemeEnum(v) for v in self.theme]

        if not isinstance(self.category, list):
            self.category = [self.category] if self.category is not None else []
        self.category = [v if isinstance(v, str) else str(v) for v in self.category]

        if self.description is not None and not isinstance(self.description, str):
            self.description = str(self.description)

        if self.abstract is not None and not isinstance(self.abstract, str):
            self.abstract = str(self.abstract)

        if not isinstance(self.relatedItem, list):
            self.relatedItem = [self.relatedItem] if self.relatedItem is not None else []
        self.relatedItem = [v if isinstance(v, RelatedItem) else RelatedItem(**as_dict(v)) for v in self.relatedItem]

        if not isinstance(self.keywords, list):
            self.keywords = [self.keywords] if self.keywords is not None else []
        self.keywords = [v if isinstance(v, str) else str(v) for v in self.keywords]

        self._normalize_inlined_as_list(slot_name="ontology_annotations", slot_type=OntologyAnnotation, key_name="term_id", keyed=True)

        if self.datasetName is not None and not isinstance(self.datasetName, str):
            self.datasetName = str(self.datasetName)

        if not isinstance(self.funding, list):
            self.funding = [self.funding] if self.funding is not None else []
        self.funding = [v if isinstance(v, Funding) else Funding(**as_dict(v)) for v in self.funding]

        if self.dataset_url is not None and not isinstance(self.dataset_url, URI):
            self.dataset_url = URI(self.dataset_url)

        if self.issue is not None and not isinstance(self.issue, str):
            self.issue = str(self.issue)

        if self.journal_license_url is not None and not isinstance(self.journal_license_url, str):
            self.journal_license_url = str(self.journal_license_url)

        if self.journal_name is not None and not isinstance(self.journal_name, str):
            self.journal_name = str(self.journal_name)

        if self.journal_open_access_flag is not None and not isinstance(self.journal_open_access_flag, str):
            self.journal_open_access_flag = str(self.journal_open_access_flag)

        if self.journal_type is not None and not isinstance(self.journal_type, str):
            self.journal_type = str(self.journal_type)

        if self.journal_issn is not None and not isinstance(self.journal_issn, str):
            self.journal_issn = str(self.journal_issn)

        if self.volume is not None and not isinstance(self.volume, str):
            self.volume = str(self.volume)

        if self.publication_date_text is not None and not isinstance(self.publication_date_text, str):
            self.publication_date_text = str(self.publication_date_text)

        if self.publisher_information is not None and not isinstance(self.publisher_information, str):
            self.publisher_information = str(self.publisher_information)

        if self.country_publication_code is not None and not isinstance(self.country_publication_code, str):
            self.country_publication_code = str(self.country_publication_code)

        if self.country_publication is not None and not isinstance(self.country_publication, str):
            self.country_publication = str(self.country_publication)

        if self.conference_information is not None and not isinstance(self.conference_information, str):
            self.conference_information = str(self.conference_information)

        if self.conference_type is not None and not isinstance(self.conference_type, str):
            self.conference_type = str(self.conference_type)

        if self.conference_title is not None and not isinstance(self.conference_title, str):
            self.conference_title = str(self.conference_title)

        if self.conference_location is not None and not isinstance(self.conference_location, str):
            self.conference_location = str(self.conference_location)

        if self.conference_date is not None and not isinstance(self.conference_date, str):
            self.conference_date = str(self.conference_date)

        if self.peer_reviewed_flag is not None and not isinstance(self.peer_reviewed_flag, Bool):
            self.peer_reviewed_flag = Bool(self.peer_reviewed_flag)

        if self.edition is not None and not isinstance(self.edition, str):
            self.edition = str(self.edition)

        if self.product_size is not None and not isinstance(self.product_size, str):
            self.product_size = str(self.product_size)

        if not isinstance(self.languages, list):
            self.languages = [self.languages] if self.languages is not None else []
        self.languages = [v if isinstance(v, str) else str(v) for v in self.languages]

        if self.patent_assignee is not None and not isinstance(self.patent_assignee, str):
            self.patent_assignee = str(self.patent_assignee)

        if self.patent_file_date is not None and not isinstance(self.patent_file_date, XSDDate):
            self.patent_file_date = XSDDate(self.patent_file_date)

        if self.patent_priority_date is not None and not isinstance(self.patent_priority_date, XSDDate):
            self.patent_priority_date = XSDDate(self.patent_priority_date)

        if self.code_repository_url is not None and not isinstance(self.code_repository_url, URI):
            self.code_repository_url = URI(self.code_repository_url)

        if not isinstance(self.programming_languages, list):
            self.programming_languages = [self.programming_languages] if self.programming_languages is not None else []
        self.programming_languages = [v if isinstance(v, str) else str(v) for v in self.programming_languages]

        if not isinstance(self.licenses, list):
            self.licenses = [self.licenses] if self.licenses is not None else []
        self.licenses = [v if isinstance(v, str) else str(v) for v in self.licenses]

        if self.software_version is not None and not isinstance(self.software_version, str):
            self.software_version = str(self.software_version)

        if not isinstance(self.media, list):
            self.media = [self.media] if self.media is not None else []
        self.media = [v if isinstance(v, MediaSet) else MediaSet(**as_dict(v)) for v in self.media]

        if not isinstance(self.geolocations, list):
            self.geolocations = [self.geolocations] if self.geolocations is not None else []
        self.geolocations = [v if isinstance(v, Geolocation) else Geolocation(**as_dict(v)) for v in self.geolocations]

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Individual(YAMLRoot):
    """
    An individual involved in the dataset.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = SCHEMA["Person"]
    class_class_curie: ClassVar[str] = "schema:Person"
    class_name: ClassVar[str] = "Individual"
    class_model_uri: ClassVar[URIRef] = BRC.Individual

    name: Optional[str] = None
    email: Optional[str] = None
    primaryContact: Optional[Union[bool, Bool]] = None
    affiliation: Optional[str] = None
    affiliations: Optional[Union[Union[dict, "BRCOrganization"], list[Union[dict, "BRCOrganization"]]]] = empty_list()
    orcid: Optional[Union[str, URIorCURIE]] = None
    individual_roles: Optional[Union[Union[str, "IndividualRoleEnum"], list[Union[str, "IndividualRoleEnum"]]]] = empty_list()

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.name is not None and not isinstance(self.name, str):
            self.name = str(self.name)

        if self.email is not None and not isinstance(self.email, str):
            self.email = str(self.email)

        if self.primaryContact is not None and not isinstance(self.primaryContact, Bool):
            self.primaryContact = Bool(self.primaryContact)

        if self.affiliation is not None and not isinstance(self.affiliation, str):
            self.affiliation = str(self.affiliation)

        if not isinstance(self.affiliations, list):
            self.affiliations = [self.affiliations] if self.affiliations is not None else []
        self.affiliations = [v if isinstance(v, BRCOrganization) else BRCOrganization(**as_dict(v)) for v in self.affiliations]

        if self.orcid is not None and not isinstance(self.orcid, URIorCURIE):
            self.orcid = URIorCURIE(self.orcid)

        if not isinstance(self.individual_roles, list):
            self.individual_roles = [self.individual_roles] if self.individual_roles is not None else []
        self.individual_roles = [v if isinstance(v, IndividualRoleEnum) else IndividualRoleEnum(v) for v in self.individual_roles]

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class OntologyAnnotation(YAMLRoot):
    """
    A structured reference to an ontology term used to annotate a dataset. This captures both the local display name
    used in BRC metadata and the canonical label used by the source ontology.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["OntologyAnnotation"]
    class_class_curie: ClassVar[str] = "brc:OntologyAnnotation"
    class_name: ClassVar[str] = "OntologyAnnotation"
    class_model_uri: ClassVar[URIRef] = BRC.OntologyAnnotation

    term_id: Union[str, OntologyAnnotationTermId] = None
    preferred_name: str = None
    canonical_name: str = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self._is_empty(self.term_id):
            self.MissingRequiredField("term_id")
        if not isinstance(self.term_id, OntologyAnnotationTermId):
            self.term_id = OntologyAnnotationTermId(self.term_id)

        if self._is_empty(self.preferred_name):
            self.MissingRequiredField("preferred_name")
        if not isinstance(self.preferred_name, str):
            self.preferred_name = str(self.preferred_name)

        if self._is_empty(self.canonical_name):
            self.MissingRequiredField("canonical_name")
        if not isinstance(self.canonical_name, str):
            self.canonical_name = str(self.canonical_name)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Contributor(Individual):
    """
    An individual who contributed to the dataset in some manner, not necessarily as an author.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["Contributor"]
    class_class_curie: ClassVar[str] = "brc:Contributor"
    class_name: ClassVar[str] = "Contributor"
    class_model_uri: ClassVar[URIRef] = BRC.Contributor

    contributorType: Optional[Union[str, "ContributorTypeCodes"]] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.contributorType is not None and not isinstance(self.contributorType, ContributorTypeCodes):
            self.contributorType = ContributorTypeCodes(self.contributorType)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Funding(YAMLRoot):
    """
    Funding source for the dataset. Each item corresponds to a single award or grant.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["Funding"]
    class_class_curie: ClassVar[str] = "brc:Funding"
    class_name: ClassVar[str] = "Funding"
    class_model_uri: ClassVar[URIRef] = BRC.Funding

    fundingOrganization: Optional[Union[dict, "BRCOrganization"]] = None
    awardNumber: Optional[str] = None
    awardTitle: Optional[str] = None
    awardURI: Optional[Union[str, URIorCURIE]] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.fundingOrganization is not None and not isinstance(self.fundingOrganization, BRCOrganization):
            self.fundingOrganization = BRCOrganization(**as_dict(self.fundingOrganization))

        if self.awardNumber is not None and not isinstance(self.awardNumber, str):
            self.awardNumber = str(self.awardNumber)

        if self.awardTitle is not None and not isinstance(self.awardTitle, str):
            self.awardTitle = str(self.awardTitle)

        if self.awardURI is not None and not isinstance(self.awardURI, URIorCURIE):
            self.awardURI = URIorCURIE(self.awardURI)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class BRCOrganization(YAMLRoot):
    """
    An organization involved in the dataset, such as a funder, an affiliation, or an organizational author. This may
    be any organization (a university, national laboratory, consortium, or agency), not only a Bioenergy Research
    Center. The name denotes that this is the BRC schema's model of an organization, rather than the one defined by
    OSTI, though the classes are similar.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["BRCOrganization"]
    class_class_curie: ClassVar[str] = "brc:BRCOrganization"
    class_name: ClassVar[str] = "BRCOrganization"
    class_model_uri: ClassVar[URIRef] = BRC.BRCOrganization

    organizationName: Optional[str] = None
    parentOrganization: Optional[Union[dict, "BRCOrganization"]] = None
    wikidata_id: Optional[Union[str, WikidataIdentifier]] = None
    ror_id: Optional[Union[str, RorIdentifier]] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.organizationName is not None and not isinstance(self.organizationName, str):
            self.organizationName = str(self.organizationName)

        if self.parentOrganization is not None and not isinstance(self.parentOrganization, BRCOrganization):
            self.parentOrganization = BRCOrganization(**as_dict(self.parentOrganization))

        if self.wikidata_id is not None and not isinstance(self.wikidata_id, WikidataIdentifier):
            self.wikidata_id = WikidataIdentifier(self.wikidata_id)

        if self.ror_id is not None and not isinstance(self.ror_id, RorIdentifier):
            self.ror_id = RorIdentifier(self.ror_id)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Organism(YAMLRoot):
    """
    An organism studied in the dataset.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["Organism"]
    class_class_curie: ClassVar[str] = "brc:Organism"
    class_name: ClassVar[str] = "Organism"
    class_model_uri: ClassVar[URIRef] = BRC.Organism

    scientificName: Optional[str] = None
    NCBITaxID: Optional[int] = None
    taxon_ids: Optional[Union[str, list[str]]] = empty_list()
    strains: Optional[Union[str, list[str]]] = empty_list()

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.scientificName is not None and not isinstance(self.scientificName, str):
            self.scientificName = str(self.scientificName)

        if self.NCBITaxID is not None and not isinstance(self.NCBITaxID, int):
            self.NCBITaxID = int(self.NCBITaxID)

        if not isinstance(self.taxon_ids, list):
            self.taxon_ids = [self.taxon_ids] if self.taxon_ids is not None else []
        self.taxon_ids = [v if isinstance(v, str) else str(v) for v in self.taxon_ids]

        if not isinstance(self.strains, list):
            self.strains = [self.strains] if self.strains is not None else []
        self.strains = [v if isinstance(v, str) else str(v) for v in self.strains]

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Plasmid(YAMLRoot):
    """
    Description of plasmid or other molecular vector features.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["Plasmid"]
    class_class_curie: ClassVar[str] = "brc:Plasmid"
    class_name: ClassVar[str] = "Plasmid"
    class_model_uri: ClassVar[URIRef] = BRC.Plasmid

    id: Optional[str] = None
    description: Optional[str] = None
    backbone: Optional[str] = None
    host: Optional[Union[dict, Organism]] = None
    ori: Optional[str] = None
    promoters: Optional[Union[str, list[str]]] = empty_list()
    replicates_in: Optional[Union[Union[dict, Organism], list[Union[dict, Organism]]]] = empty_list()
    selection_markers: Optional[Union[str, list[str]]] = empty_list()

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.id is not None and not isinstance(self.id, str):
            self.id = str(self.id)

        if self.description is not None and not isinstance(self.description, str):
            self.description = str(self.description)

        if self.backbone is not None and not isinstance(self.backbone, str):
            self.backbone = str(self.backbone)

        if self.host is not None and not isinstance(self.host, Organism):
            self.host = Organism(**as_dict(self.host))

        if self.ori is not None and not isinstance(self.ori, str):
            self.ori = str(self.ori)

        if not isinstance(self.promoters, list):
            self.promoters = [self.promoters] if self.promoters is not None else []
        self.promoters = [v if isinstance(v, str) else str(v) for v in self.promoters]

        if not isinstance(self.replicates_in, list):
            self.replicates_in = [self.replicates_in] if self.replicates_in is not None else []
        self.replicates_in = [v if isinstance(v, Organism) else Organism(**as_dict(v)) for v in self.replicates_in]

        if not isinstance(self.selection_markers, list):
            self.selection_markers = [self.selection_markers] if self.selection_markers is not None else []
        self.selection_markers = [v if isinstance(v, str) else str(v) for v in self.selection_markers]

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class RelatedItem(YAMLRoot):
    """
    A related publication or item, including cited publications.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["RelatedItem"]
    class_class_curie: ClassVar[str] = "brc:RelatedItem"
    class_name: ClassVar[str] = "RelatedItem"
    class_model_uri: ClassVar[URIRef] = BRC.RelatedItem

    title: Optional[str] = None
    relatedItemType: Optional[Union[str, "CitedItemType"]] = None
    relatedItemIdentifier: Optional[Union[str, URIorCURIE]] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.title is not None and not isinstance(self.title, str):
            self.title = str(self.title)

        if self.relatedItemType is not None and not isinstance(self.relatedItemType, CitedItemType):
            self.relatedItemType = CitedItemType(self.relatedItemType)

        if self.relatedItemIdentifier is not None and not isinstance(self.relatedItemIdentifier, URIorCURIE):
            self.relatedItemIdentifier = URIorCURIE(self.relatedItemIdentifier)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class MediaSet(YAMLRoot):
    """
    Metadata about a group of files associated with this dataset. This mirrors the OSTI media-set structure to
    preserve package-level details.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["MediaSet"]
    class_class_curie: ClassVar[str] = "brc:MediaSet"
    class_name: ClassVar[str] = "MediaSet"
    class_model_uri: ClassVar[URIRef] = BRC.MediaSet

    media_id: Optional[int] = None
    revision: Optional[int] = None
    access_limitations: Optional[Union[str, list[str]]] = empty_list()
    osti_id: Optional[int] = None
    document_page_count: Optional[int] = None
    mime_type: Optional[str] = None
    media_title: Optional[str] = None
    media_source: Optional[str] = None
    date_added: Optional[Union[str, XSDDateTime]] = None
    date_updated: Optional[Union[str, XSDDateTime]] = None
    date_valid_end: Optional[Union[str, XSDDateTime]] = None
    files: Optional[Union[Union[dict, "MediaFile"], list[Union[dict, "MediaFile"]]]] = empty_list()

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.media_id is not None and not isinstance(self.media_id, int):
            self.media_id = int(self.media_id)

        if self.revision is not None and not isinstance(self.revision, int):
            self.revision = int(self.revision)

        if not isinstance(self.access_limitations, list):
            self.access_limitations = [self.access_limitations] if self.access_limitations is not None else []
        self.access_limitations = [v if isinstance(v, str) else str(v) for v in self.access_limitations]

        if self.osti_id is not None and not isinstance(self.osti_id, int):
            self.osti_id = int(self.osti_id)

        if self.document_page_count is not None and not isinstance(self.document_page_count, int):
            self.document_page_count = int(self.document_page_count)

        if self.mime_type is not None and not isinstance(self.mime_type, str):
            self.mime_type = str(self.mime_type)

        if self.media_title is not None and not isinstance(self.media_title, str):
            self.media_title = str(self.media_title)

        if self.media_source is not None and not isinstance(self.media_source, str):
            self.media_source = str(self.media_source)

        if self.date_added is not None and not isinstance(self.date_added, XSDDateTime):
            self.date_added = XSDDateTime(self.date_added)

        if self.date_updated is not None and not isinstance(self.date_updated, XSDDateTime):
            self.date_updated = XSDDateTime(self.date_updated)

        if self.date_valid_end is not None and not isinstance(self.date_valid_end, XSDDateTime):
            self.date_valid_end = XSDDateTime(self.date_valid_end)

        if not isinstance(self.files, list):
            self.files = [self.files] if self.files is not None else []
        self.files = [v if isinstance(v, MediaFile) else MediaFile(**as_dict(v)) for v in self.files]

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class MediaFile(YAMLRoot):
    """
    Metadata about a particular file or off-site resource associated with a dataset. This mirrors the OSTI media-file
    structure to preserve file-level details.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = BRC["MediaFile"]
    class_class_curie: ClassVar[str] = "brc:MediaFile"
    class_name: ClassVar[str] = "MediaFile"
    class_model_uri: ClassVar[URIRef] = BRC.MediaFile

    media_file_id: Optional[int] = None
    media_id: Optional[int] = None
    checksum: Optional[str] = None
    revision: Optional[int] = None
    parent_media_file_id: Optional[int] = None
    media_type: Optional[str] = None
    url: Optional[str] = None
    mime_type: Optional[str] = None
    media_source: Optional[str] = None
    file_size_bytes: Optional[int] = None
    duration_seconds: Optional[int] = None
    document_page_count: Optional[int] = None
    subtitle_tracks: Optional[int] = None
    video_tracks: Optional[int] = None
    pdf_version: Optional[str] = None
    pdfa_conformance: Optional[str] = None
    pdfa_part: Optional[str] = None
    pdfua_part: Optional[str] = None
    date_file_added: Optional[Union[str, XSDDateTime]] = None
    date_file_updated: Optional[Union[str, XSDDateTime]] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self.media_file_id is not None and not isinstance(self.media_file_id, int):
            self.media_file_id = int(self.media_file_id)

        if self.media_id is not None and not isinstance(self.media_id, int):
            self.media_id = int(self.media_id)

        if self.checksum is not None and not isinstance(self.checksum, str):
            self.checksum = str(self.checksum)

        if self.revision is not None and not isinstance(self.revision, int):
            self.revision = int(self.revision)

        if self.parent_media_file_id is not None and not isinstance(self.parent_media_file_id, int):
            self.parent_media_file_id = int(self.parent_media_file_id)

        if self.media_type is not None and not isinstance(self.media_type, str):
            self.media_type = str(self.media_type)

        if self.url is not None and not isinstance(self.url, str):
            self.url = str(self.url)

        if self.mime_type is not None and not isinstance(self.mime_type, str):
            self.mime_type = str(self.mime_type)

        if self.media_source is not None and not isinstance(self.media_source, str):
            self.media_source = str(self.media_source)

        if self.file_size_bytes is not None and not isinstance(self.file_size_bytes, int):
            self.file_size_bytes = int(self.file_size_bytes)

        if self.duration_seconds is not None and not isinstance(self.duration_seconds, int):
            self.duration_seconds = int(self.duration_seconds)

        if self.document_page_count is not None and not isinstance(self.document_page_count, int):
            self.document_page_count = int(self.document_page_count)

        if self.subtitle_tracks is not None and not isinstance(self.subtitle_tracks, int):
            self.subtitle_tracks = int(self.subtitle_tracks)

        if self.video_tracks is not None and not isinstance(self.video_tracks, int):
            self.video_tracks = int(self.video_tracks)

        if self.pdf_version is not None and not isinstance(self.pdf_version, str):
            self.pdf_version = str(self.pdf_version)

        if self.pdfa_conformance is not None and not isinstance(self.pdfa_conformance, str):
            self.pdfa_conformance = str(self.pdfa_conformance)

        if self.pdfa_part is not None and not isinstance(self.pdfa_part, str):
            self.pdfa_part = str(self.pdfa_part)

        if self.pdfua_part is not None and not isinstance(self.pdfua_part, str):
            self.pdfua_part = str(self.pdfua_part)

        if self.date_file_added is not None and not isinstance(self.date_file_added, XSDDateTime):
            self.date_file_added = XSDDateTime(self.date_file_added)

        if self.date_file_updated is not None and not isinstance(self.date_file_updated, XSDDateTime):
            self.date_file_updated = XSDDateTime(self.date_file_updated)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class Geolocation(YAMLRoot):
    """
    A geographic location associated with a dataset: a single point, a bounding box, or a polygon. Coordinates are WGS
    84 decimal degrees. This mirrors the OSTI E-Link 2.0 Geolocation structure, adding optional accuracy values. Many
    legacy coordinates were backfilled from place names or site descriptions, so leave the accuracy slots empty when
    the accuracy is not known rather than guessing.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = DCTERMS["Location"]
    class_class_curie: ClassVar[str] = "dcterms:Location"
    class_name: ClassVar[str] = "Geolocation"
    class_model_uri: ClassVar[URIRef] = BRC.Geolocation

    points: Union[Union[dict, "GeoPoint"], list[Union[dict, "GeoPoint"]]] = None
    geolocation_type: Optional[Union[str, "GeolocationTypeEnum"]] = None
    label: Optional[str] = None
    horizontal_accuracy: Optional[float] = None
    vertical_accuracy: Optional[float] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self._is_empty(self.points):
            self.MissingRequiredField("points")
        self._normalize_inlined_as_list(slot_name="points", slot_type=GeoPoint, key_name="latitude", keyed=False)

        if self.geolocation_type is not None and not isinstance(self.geolocation_type, GeolocationTypeEnum):
            self.geolocation_type = GeolocationTypeEnum(self.geolocation_type)

        if self.label is not None and not isinstance(self.label, str):
            self.label = str(self.label)

        if self.horizontal_accuracy is not None and not isinstance(self.horizontal_accuracy, float):
            self.horizontal_accuracy = float(self.horizontal_accuracy)

        if self.vertical_accuracy is not None and not isinstance(self.vertical_accuracy, float):
            self.vertical_accuracy = float(self.vertical_accuracy)

        super().__post_init__(**kwargs)


@dataclass(repr=False)
class GeoPoint(YAMLRoot):
    """
    A single geographic point, in WGS 84 decimal degrees, with an optional altitude. Mirrors the point structure of
    OSTI E-Link 2.0, which has latitude and longitude only.
    """
    _inherited_slots: ClassVar[list[str]] = []

    class_class_uri: ClassVar[URIRef] = SCHEMA["GeoCoordinates"]
    class_class_curie: ClassVar[str] = "schema:GeoCoordinates"
    class_name: ClassVar[str] = "GeoPoint"
    class_model_uri: ClassVar[URIRef] = BRC.GeoPoint

    latitude: float = None
    longitude: float = None
    altitude: Optional[float] = None

    def __post_init__(self, *_: str, **kwargs: Any):
        if self._is_empty(self.latitude):
            self.MissingRequiredField("latitude")
        if not isinstance(self.latitude, float):
            self.latitude = float(self.latitude)

        if self._is_empty(self.longitude):
            self.MissingRequiredField("longitude")
        if not isinstance(self.longitude, float):
            self.longitude = float(self.longitude)

        if self.altitude is not None and not isinstance(self.altitude, float):
            self.altitude = float(self.altitude)

        super().__post_init__(**kwargs)


# Enumerations
class ProductTypeEnum(EnumDefinitionImpl):
    """
    The type of research product a record describes. Apart from SW, the codes and their meanings match the ProductType
    of OSTI E-Link 2.0 (https://www.osti.gov/elink2api/). DA is a dataset; SW is software; all other codes are
    publications or other non-dataset products.
    """
    AR = PermissibleValue(
        text="AR",
        description="Accomplishment Report")
    B = PermissibleValue(
        text="B",
        description="Book")
    CO = PermissibleValue(
        text="CO",
        description="Conference (a conference paper, presentation, or poster)")
    DA = PermissibleValue(
        text="DA",
        description="Dataset",
        meaning=SCHEMA["Dataset"])
    FS = PermissibleValue(
        text="FS",
        description="Factsheet")
    JA = PermissibleValue(
        text="JA",
        description="Journal Article",
        meaning=IAO["0000013"])
    MI = PermissibleValue(
        text="MI",
        description="Miscellaneous")
    OT = PermissibleValue(
        text="OT",
        description="Other. Describe the product in product_type_other.")
    P = PermissibleValue(
        text="P",
        description="Patent",
        meaning=IAO["0000313"])
    PA = PermissibleValue(
        text="PA",
        description="Patent Application")
    PD = PermissibleValue(
        text="PD",
        description="Program Document")
    SM = PermissibleValue(
        text="SM",
        description="Software Manual. Not the same as SM (Specialized Mix) in DatasetTypeCodes.")
    TD = PermissibleValue(
        text="TD",
        description="Thesis/Dissertation",
        meaning=SCHEMA["Thesis"])
    TR = PermissibleValue(
        text="TR",
        description="Technical Report",
        meaning=IAO["0000088"])
    SW = PermissibleValue(
        text="SW",
        description="""Software: source code or a software package, such as an entry in DOE CODE (https://www.osti.gov/doecode/). This is a BRC addition: OSTI E-Link 2.0 has no product type for software, which OSTI handles through the separate DOE CODE service. The BRC to OSTI transform keeps SW as is rather than relabel it. The public OSTI.GOV search lists DOE CODE entries with the product type name \"Software\".""",
        meaning=IAO["0000010"])

    _defn = EnumDefinition(
        name="ProductTypeEnum",
        description="""The type of research product a record describes. Apart from SW, the codes and their meanings match the ProductType of OSTI E-Link 2.0 (https://www.osti.gov/elink2api/). DA is a dataset; SW is software; all other codes are publications or other non-dataset products.""",
    )

class AnalysisType(EnumDefinitionImpl):
    """
    Type of analysis performed on the dataset.
    """
    affinity_purification = PermissibleValue(
        text="affinity_purification",
        title="affinity purification",
        meaning=MI["0004"])
    cross_linking = PermissibleValue(
        text="cross_linking",
        meaning=OBI["0000800"])
    image_analysis = PermissibleValue(
        text="image_analysis",
        title="image analysis",
        meaning=NCIT["C17606"])
    Ms_imaging = PermissibleValue(text="Ms_imaging")
    shotgun_proteomics = PermissibleValue(
        text="shotgun_proteomics",
        title="shotgun proteomics",
        meaning=ERO["0001660"])
    srm_mrm = PermissibleValue(text="srm_mrm")
    swath_ms = PermissibleValue(
        text="swath_ms",
        title="SWATH-MS protein profiling assay",
        meaning=OBI["0002958"])

    _defn = EnumDefinition(
        name="AnalysisType",
        description="Type of analysis performed on the dataset.",
    )

    @classmethod
    def _addvals(cls):
        setattr(cls, "Expression profiling",
            PermissibleValue(
                text="Expression profiling",
                title="Expression profiling",
                meaning=NCIT["C19771"]))
        setattr(cls, "Genomic - SNP calling",
            PermissibleValue(
                text="Genomic - SNP calling",
                title="Genomic SNP calling",
                meaning=NCIT["C188690"]))
        setattr(cls, "Targeted Locus (Loci)",
            PermissibleValue(
                text="Targeted Locus (Loci)",
                title="Targeted Locus Sequencing",
                meaning=OBI["0001899"]))

class BRCEnum(EnumDefinitionImpl):
    """
    Bioenergy Research Center affiliation.
    """
    CABBI = PermissibleValue(
        text="CABBI",
        description="Center for Advanced Bioenergy and Bioproducts Innovation")
    CBI = PermissibleValue(
        text="CBI",
        description="""Center for Bioenergy Innovation. CBI is the successor to the BioEnergy Science Center (BESC), and CBI datasets may include legacy data produced by BESC. Use CBI for BESC data.""")
    GLBRC = PermissibleValue(
        text="GLBRC",
        description="Great Lakes Bioenergy Research Center")
    JBEI = PermissibleValue(
        text="JBEI",
        description="Joint BioEnergy Institute")

    _defn = EnumDefinition(
        name="BRCEnum",
        description="Bioenergy Research Center affiliation.",
    )

class CitedItemType(EnumDefinitionImpl):
    """
    Type of cited item, e.g., journal article.
    """
    JournalArticle = PermissibleValue(
        text="JournalArticle",
        description="Journal article",
        meaning=IAO["0000013"])
    Book = PermissibleValue(
        text="Book",
        description="Book",
        meaning=SCHEMA["book"])
    Dataset = PermissibleValue(
        text="Dataset",
        description="Dataset",
        meaning=SCHEMA["dataset"])
    Software = PermissibleValue(
        text="Software",
        description="Software",
        meaning=IAO["0000010"])
    Thesis = PermissibleValue(
        text="Thesis",
        description="Thesis",
        meaning=SCHEMA["thesis"])
    Patent = PermissibleValue(
        text="Patent",
        description="Patent",
        meaning=IAO["0000313"])
    Preprint = PermissibleValue(
        text="Preprint",
        description="Preprint",
        meaning=SCHEMA["Publication"])
    Presentation = PermissibleValue(
        text="Presentation",
        description="Presentation",
        meaning=SCHEMA["PresentationDigitalDocument"])
    Report = PermissibleValue(
        text="Report",
        description="Report",
        meaning=IAO["0000088"])
    Webpage = PermissibleValue(
        text="Webpage",
        description="Webpage",
        meaning=SCHEMA["WebPage"])
    WebApplication = PermissibleValue(
        text="WebApplication",
        description="Web application",
        meaning=SCHEMA["WebApplication"])

    _defn = EnumDefinition(
        name="CitedItemType",
        description="Type of cited item, e.g., journal article.",
    )

class IndividualRoleEnum(EnumDefinitionImpl):
    """
    Roles an individual may hold for a dataset, particularly with respect to authorship.
    """
    FirstAuthor = PermissibleValue(
        text="FirstAuthor",
        description="""An author credited as a first author. By default this is the first creator in the author list, but several creators may share this role when they are designated co-first authors.""")
    ContributingAuthor = PermissibleValue(
        text="ContributingAuthor",
        description="An author credited in the author list who is not a first author.")
    CorrespondingAuthor = PermissibleValue(
        text="CorrespondingAuthor",
        description="""The author to whom correspondence should be addressed: the author to contact with any communications about the dataset or its associated publication. This may or may not be the same individual as the dataset's primary contact (see primaryContact). A corresponding author also holds an authorship role such as FirstAuthor or ContributingAuthor.""")

    _defn = EnumDefinition(
        name="IndividualRoleEnum",
        description="Roles an individual may hold for a dataset, particularly with respect to authorship.",
    )

class ContributorTypeCodes(EnumDefinitionImpl):
    """
    The type of contribution. These values are based on the OSTI schema (ELINK 241.6).
    """
    ContactPerson = PermissibleValue(
        text="ContactPerson",
        description="""Person with knowledge of how to access, troubleshoot, or otherwise field issues related to the resource.""")
    DataCollector = PermissibleValue(
        text="DataCollector",
        description="""Person/institution responsible for finding or gathering data under the guidelines of the author(s) or Principal Investigator.""")
    DataCurator = PermissibleValue(
        text="DataCurator",
        description="""Person tasked with reviewing, enhancing, cleaning, or standardizing metadata and the associated data submitted.""")
    DataManager = PermissibleValue(
        text="DataManager",
        description="""Person (or organization with a staff of data managers, such as a data centre) responsible for maintaining the finished resource.""")
    Distributor = PermissibleValue(
        text="Distributor",
        description="""Institution tasked with responsibility to generate/disseminate copies of the resource in either electronic or print form.""")
    Editor = PermissibleValue(
        text="Editor",
        description="A person who oversees the details related to the publication format of the resource.")
    HostingInstitution = PermissibleValue(
        text="HostingInstitution",
        description="The organization allowing the resource to be available on the internet.")
    Producer = PermissibleValue(
        text="Producer",
        description="Typically a person or organization responsible for the artistry and form of a media product.")
    ProjectLeader = PermissibleValue(
        text="ProjectLeader",
        description="""Person officially designated as head of project team instrumental in the work necessary to development of the resource.""")
    ProjectManager = PermissibleValue(
        text="ProjectManager",
        description="""Person officially designated as manager of a project. Project may consist of one or many project teams and sub-teams.""")
    ProjectMember = PermissibleValue(
        text="ProjectMember",
        description="Person on the membership list of a designated project/project team.")
    RegistrationAgency = PermissibleValue(
        text="RegistrationAgency",
        description="""Institution officially appointed by a Registration Authority to handle specific tasks within a defined area of responsibility.""")
    RegistrationAuthority = PermissibleValue(
        text="RegistrationAuthority",
        description="""A standards-setting body from which Registration Agencies obtain official recognition and guidance.""")
    RelatedPerson = PermissibleValue(
        text="RelatedPerson",
        description="""Person with no specifically defined role in the development of the resource, but who is someone the author wishes to recognize.""")
    Researcher = PermissibleValue(
        text="Researcher",
        description="A person involved in analyzing data or the results of an experiment or formal study.")
    ResearchGroup = PermissibleValue(
        text="ResearchGroup",
        description="""Refers to a group of individuals with a lab, department, or division; the group has a particular, defined focus of activity.""")
    RightsHolder = PermissibleValue(
        text="RightsHolder",
        description="""Person or institution owning or managing property rights, including intellectual property rights over the resource.""")
    Sponsor = PermissibleValue(
        text="Sponsor",
        description="""Person or organization that issued a contract or under the auspices of which a work has been performed.""")
    Supervisor = PermissibleValue(
        text="Supervisor",
        description="""Designated administrator over one or more groups working to produce a resource or over one or more steps of development process.""")
    WorkPackageLeader = PermissibleValue(
        text="WorkPackageLeader",
        description="A Work Package is a recognized data product, not all of which is included in publication.")
    Other = PermissibleValue(
        text="Other",
        description="""Any person or institution making a significant contribution, but whose contribution does not \"fit\".""")

    _defn = EnumDefinition(
        name="ContributorTypeCodes",
        description="The type of contribution. These values are based on the OSTI schema (ELINK 241.6).",
    )

class GeolocationTypeEnum(EnumDefinitionImpl):
    """
    The shape of a geolocation. Matches the OSTI E-Link 2.0 geolocation types.
    """
    POINT = PermissibleValue(
        text="POINT",
        description="A single point.")
    BOX = PermissibleValue(
        text="BOX",
        description="A bounding box, given by its northwest and southeast corners.")
    POLYGON = PermissibleValue(
        text="POLYGON",
        description="A closed polygon, given by four or more points with the first point repeated as the last.")

    _defn = EnumDefinition(
        name="GeolocationTypeEnum",
        description="The shape of a geolocation. Matches the OSTI E-Link 2.0 geolocation types.",
    )

class DatasetTypeCodes(EnumDefinitionImpl):
    """
    High-level type of the main content of the dataset, following OSTI categories. See
    https://www.osti.gov/elink/F2416instruct.jsp
    """
    AS = PermissibleValue(
        text="AS",
        description="""Animations/Simulations - Animations and simulations resulting from runs of computer models or similar software.""")
    GD = PermissibleValue(
        text="GD",
        description="""Genome/Genetics Data - Information that is numeric or alpha-numeric in nature (such as gene sequences) or that is a specialized mix of text and non-text information conveying results of genetics/genome research.""")
    IM = PermissibleValue(
        text="IM",
        description="""Interactive Data Map(s) - A non-static interface and the GIS data and/or shape files that generate it.""")
    ND = PermissibleValue(
        text="ND",
        description="""Numeric Data - Data primarily expressed with numbers; other content is secondary and supporting.""")
    IP = PermissibleValue(
        text="IP",
        description="""Still Images or Photos - A collection of images or photographs that are produced by a scientific instrument or that convey scientific results of experiments. Scientific images that might constitute a dataset could be images of cells or molecules that are typically taken with electron microscopes, 3-D structures of proteins or nanomaterials, images captured during an accelerator run, images from astronomy, etc.""")
    FP = PermissibleValue(
        text="FP",
        description="""Figures/Plots - A dataset consisting mainly of data diagrams, graphs and charts, diagrams or schematic drawings.""")
    SM = PermissibleValue(
        text="SM",
        description="""Specialized Mix - This \"type\" may be used to indicate a dataset made up of content that doesn't fit into one of the other \"type\" categories. The content of a \"specialized mix\" dataset could have some of everything in this list, for example, but is clearly focused on data and does not have a \"format\", such as a technical report that is focused on data would.""")
    MM = PermissibleValue(
        text="MM",
        description="""Multimedia - An example of a multimedia dataset might be a video of an experiment in progress, where the camera monitors change over a number of hours.""")
    I = PermissibleValue(
        text="I",
        description="""Instrument - Use this option to relate datasets which derive from a specific DOE instrument at one of the laboratories or user facilities. This creates a central Instrument record with a DOI to link out to related datasets.""")

    _defn = EnumDefinition(
        name="DatasetTypeCodes",
        description="""High-level type of the main content of the dataset, following OSTI categories. See https://www.osti.gov/elink/F2416instruct.jsp""",
    )

class DatasetTopicEnum(EnumDefinitionImpl):
    """
    High-level topic area for the dataset. This is specific to the BRCs and is not intended to be an exhaustive list
    of topics. Where a close match exists, each value notes the corresponding OSTI subject category code (see
    https://www.osti.gov/) used when records are submitted to OSTI.
    """
    Microbiology = PermissibleValue(
        text="Microbiology",
        description="Datasets related to microbiology, including microbial physiology, growth, and development.")
    Chemistry = PermissibleValue(
        text="Chemistry",
        description="""Datasets related to inorganic, organic, physical, and analytical chemistry, including reaction mechanisms, catalysis, and chemical characterization. Distinct from Analytics & Methods, which centers on instrumentation and measurement technique.""")
    Other = PermissibleValue(
        text="Other",
        description="""The dataset has an identifiable topic that none of the more specific values above captures. Use sparingly, and prefer a specific topic where one fits.""")
    Unknown = PermissibleValue(
        text="Unknown",
        description="""A topic could not be determined for the dataset. Used as a placeholder for records imported from external sources (e.g. OSTI) that lack topic or subject information, pending curation. Carries no OSTI subject category code.""")

    _defn = EnumDefinition(
        name="DatasetTopicEnum",
        description="""High-level topic area for the dataset. This is specific to the BRCs and is not intended to be an exhaustive list of topics. Where a close match exists, each value notes the corresponding OSTI subject category code (see https://www.osti.gov/) used when records are submitted to OSTI.""",
    )

    @classmethod
    def _addvals(cls):
        setattr(cls, "Genetic Engineering",
            PermissibleValue(
                text="Genetic Engineering",
                description="""Datasets related to genetic engineering, including design and construction of genetic constructs, plasmids, and engineered organisms."""))
        setattr(cls, "Plant Biology",
            PermissibleValue(
                text="Plant Biology",
                description="""Datasets related to plant biology, including plant physiology, growth, and development."""))
        setattr(cls, "Analytics & Methods",
            PermissibleValue(
                text="Analytics & Methods",
                description="""Datasets related to analytical techniques and methods, including mass spectrometry, chromatography, and other experimental methods."""))
        setattr(cls, "Enzymes & Proteins",
            PermissibleValue(
                text="Enzymes & Proteins",
                description="""Datasets related to enzymes and proteins, including enzyme characterization, protein structure, and protein engineering."""))
        setattr(cls, "Biomass & Feedstock",
            PermissibleValue(
                text="Biomass & Feedstock",
                description="""Datasets related to biomass and feedstock, including feedstock characterization, biomass composition, and biomass conversion."""))
        setattr(cls, "Bioenergy Production",
            PermissibleValue(
                text="Bioenergy Production",
                description="""Datasets related to bioenergy production, including biofuel production, bioprocessing, and bioenergy systems."""))
        setattr(cls, "Process Engineering",
            PermissibleValue(
                text="Process Engineering",
                description="""Datasets related to process engineering, including process design, optimization, and control."""))
        setattr(cls, "Environmental Science & Sustainability",
            PermissibleValue(
                text="Environmental Science & Sustainability",
                description="""Datasets related to environmental science and sustainability, including life-cycle assessment, land use, soil and water quality, greenhouse gas emissions, and ecological impacts."""))
        setattr(cls, "Materials Science & Bioproducts",
            PermissibleValue(
                text="Materials Science & Bioproducts",
                description="""Datasets related to materials science and bioproducts, including biomaterials, polymers, composites, and material property characterization."""))
        setattr(cls, "Computational Biology & Modeling",
            PermissibleValue(
                text="Computational Biology & Modeling",
                description="""Datasets related to computational biology, modeling, and data science, including bioinformatics, simulation, and kinetic or techno-economic modeling."""))
        setattr(cls, "Microscopy & Imaging",
            PermissibleValue(
                text="Microscopy & Imaging",
                description="""Datasets produced by microscopy and imaging techniques, including atomic force microscopy, scanning and transmission electron microscopy, cryo-electron microscopy, and fluorescence imaging. Distinct from Analytics & Methods, which centers on spectrometry, chromatography, and separations. The closest OSTI subject is the general \"Other Instrumentation\" category (47); such datasets usually also carry a domain topic."""))

class DatasetThemeEnum(EnumDefinitionImpl):
    """
    High-level theme area for the dataset. This is specific to the research themes of the BRCs.
    """
    Conversion = PermissibleValue(
        text="Conversion",
        description="Datasets related to conversion processes.")
    Sustainability = PermissibleValue(
        text="Sustainability",
        description="Datasets related to sustainability.")

    _defn = EnumDefinition(
        name="DatasetThemeEnum",
        description="High-level theme area for the dataset. This is specific to the research themes of the BRCs.",
    )

    @classmethod
    def _addvals(cls):
        setattr(cls, "Feedstock Development",
            PermissibleValue(
                text="Feedstock Development",
                description="Datasets related to feedstock development."))
        setattr(cls, "Deconstruction and Separation",
            PermissibleValue(
                text="Deconstruction and Separation",
                description="Datasets related to deconstruction and separation."))

class RepositoryEnum(EnumDefinitionImpl):
    """
    Repository where the dataset is stored.
    """
    AmeriFlux = PermissibleValue(
        text="AmeriFlux",
        description="AmeriFlux")
    Dryad = PermissibleValue(
        text="Dryad",
        description="Dryad",
        meaning=ROR["00x6h5n95"])
    FigShare = PermissibleValue(
        text="FigShare",
        description="FigShare",
        meaning=ROR["041mxqs23"])
    GenBank = PermissibleValue(
        text="GenBank",
        description="GenBank")
    GEO = PermissibleValue(
        text="GEO",
        description="Gene Expression Omnibus")
    GitHub = PermissibleValue(
        text="GitHub",
        description="GitHub")
    ICE = PermissibleValue(
        text="ICE",
        description="Inventory of Composable Elements")
    iProX = PermissibleValue(
        text="iProX",
        description="Integrated Proteome Resources")
    jPOST = PermissibleValue(
        text="jPOST",
        description="Japan ProteOme STandard Repository/Database")
    MassIVE = PermissibleValue(
        text="MassIVE",
        description="Mass Spectrometry Interactive Virtual Environment")
    MetaboLights = PermissibleValue(
        text="MetaboLights",
        description="MetaboLights")
    OSTI = PermissibleValue(
        text="OSTI",
        description="Office of Scientific and Technical Information",
        meaning=ROR["031478740"])
    PanoramaPublic = PermissibleValue(
        text="PanoramaPublic",
        description="Panorama Public")
    PeptideAtlas = PermissibleValue(
        text="PeptideAtlas",
        description="PeptideAtlas")
    PISCES = PermissibleValue(
        text="PISCES",
        description="Project PISCES: Process Integration & Synthesis using Chemical Engineering Standards")
    PRIDE = PermissibleValue(
        text="PRIDE",
        description="PRoteomics IDEntifications database")
    Yoda = PermissibleValue(
        text="Yoda",
        description="Data Publication Platform of Utrecht University")
    Zenodo = PermissibleValue(
        text="Zenodo",
        description="Zenodo")

    _defn = EnumDefinition(
        name="RepositoryEnum",
        description="Repository where the dataset is stored.",
    )

    @classmethod
    def _addvals(cls):
        setattr(cls, "Bio-Protocol",
            PermissibleValue(
                text="Bio-Protocol",
                description="Bio-Protocol",
                meaning=ROR["04pvg6f08"]))
        setattr(cls, "EDI Data Portal",
            PermissibleValue(
                text="EDI Data Portal",
                description="Environmental Data Initiative Data Portal"))
        setattr(cls, "European Nucleotide Archive",
            PermissibleValue(
                text="European Nucleotide Archive",
                description="European Nucleotide Archive"))
        setattr(cls, "GLBRC Land Atlas",
            PermissibleValue(
                text="GLBRC Land Atlas",
                description="\"Great Lakes Bioenergy Research Center Land Use Data Atlas\""))
        setattr(cls, "GLBRC Sustainability",
            PermissibleValue(
                text="GLBRC Sustainability",
                description="\"Great Lakes Bioenergy Research Center Sustainability Data Catalog\""))
        setattr(cls, "Iowa State University FigShare",
            PermissibleValue(
                text="Iowa State University FigShare",
                description="Iowa State University FigShare"))
        setattr(cls, "Illinois Data Bank",
            PermissibleValue(
                text="Illinois Data Bank",
                description="Illinois Data Bank"))
        setattr(cls, "Interactive Tree of Life",
            PermissibleValue(
                text="Interactive Tree of Life",
                description="Interactive Tree of Life"))
        setattr(cls, "JGI Data Portal",
            PermissibleValue(
                text="JGI Data Portal",
                description="Joint Genome Institute Data Portal"))
        setattr(cls, "JGI Gold",
            PermissibleValue(
                text="JGI Gold",
                description="Joint Genome Institute Genome OnLine Database"))
        setattr(cls, "JGI Genome Portal",
            PermissibleValue(
                text="JGI Genome Portal",
                description="Joint Genome Institute Genome Portal"))
        setattr(cls, "JGI MycoCosm",
            PermissibleValue(
                text="JGI MycoCosm",
                description="Joint Genome Institute MycoCosm"))
        setattr(cls, "JGI Phytozome",
            PermissibleValue(
                text="JGI Phytozome",
                description="Joint Genome Institute Phytozome"))
        setattr(cls, "Mendeley Data",
            PermissibleValue(
                text="Mendeley Data",
                description="Mendeley Data",
                meaning=ROR["01t2a8a42"]))
        setattr(cls, "Metabolomics Workbench",
            PermissibleValue(
                text="Metabolomics Workbench",
                description="Metabolomics Workbench"))
        setattr(cls, "National Microbiome Data Collaborative",
            PermissibleValue(
                text="National Microbiome Data Collaborative",
                description="\"National Microbiome Data Collaborative\"",
                meaning=ROR["05cwx3318"]))
        setattr(cls, "NCBI BioProject",
            PermissibleValue(
                text="NCBI BioProject",
                description="National Center for Biotechnology Information BioProject"))
        setattr(cls, "NCBI SRA",
            PermissibleValue(
                text="NCBI SRA",
                description="\"National Center for Biotechnology Information Sequence Read Archive\""))
        setattr(cls, "Open Science Framework",
            PermissibleValue(
                text="Open Science Framework",
                description="Open Science Framework"))
        setattr(cls, "ORNL DAAC",
            PermissibleValue(
                text="ORNL DAAC",
                description="\"Oak Ridge National Laboratory Distributed Active Archive Center\""))
        setattr(cls, "Princeton Data Commons",
            PermissibleValue(
                text="Princeton Data Commons",
                description="Princeton Data Commons"))
        setattr(cls, "Protein Data Bank",
            PermissibleValue(
                text="Protein Data Bank",
                description="RCSB Protein Data Bank"))
        setattr(cls, "Protocols.io",
            PermissibleValue(
                text="Protocols.io",
                description="Protocols.io"))
        setattr(cls, "The Cambridge Crystallographic Data Centre",
            PermissibleValue(
                text="The Cambridge Crystallographic Data Centre",
                description="The Cambridge Crystallographic Data Centre",
                meaning=ROR["00zbfm828"]))

# Slots
class slots:
    pass

slots.datasetCollection__datasets = Slot(uri=BRC.datasets, name="datasetCollection__datasets", curie=BRC.curie('datasets'),
                   model_uri=BRC.datasetCollection__datasets, domain=None, range=Optional[Union[Union[dict, Dataset], list[Union[dict, Dataset]]]])

slots.datasetCollection__schema_version = Slot(uri=BRC.schema_version, name="datasetCollection__schema_version", curie=BRC.curie('schema_version'),
                   model_uri=BRC.datasetCollection__schema_version, domain=None, range=Optional[str])

slots.dataset__id = Slot(uri=SCHEMA.identifier, name="dataset__id", curie=SCHEMA.curie('identifier'),
                   model_uri=BRC.dataset__id, domain=None, range=Optional[Union[str, URIorCURIE]])

slots.dataset__active = Slot(uri=BRC.active, name="dataset__active", curie=BRC.curie('active'),
                   model_uri=BRC.dataset__active, domain=None, range=Optional[Union[bool, Bool]])

slots.dataset__alert = Slot(uri=BRC.alert, name="dataset__alert", curie=BRC.curie('alert'),
                   model_uri=BRC.dataset__alert, domain=None, range=Optional[Union[bool, Bool]])

slots.dataset__title = Slot(uri=DCTERMS.title, name="dataset__title", curie=DCTERMS.curie('title'),
                   model_uri=BRC.dataset__title, domain=None, range=str)

slots.dataset__date = Slot(uri=DCTERMS.date, name="dataset__date", curie=DCTERMS.curie('date'),
                   model_uri=BRC.dataset__date, domain=None, range=Union[str, XSDDate])

slots.dataset__creator = Slot(uri=DCTERMS.creator, name="dataset__creator", curie=DCTERMS.curie('creator'),
                   model_uri=BRC.dataset__creator, domain=None, range=Optional[Union[Union[dict, Individual], list[Union[dict, Individual]]]])

slots.dataset__organizational_creators = Slot(uri=DCTERMS.creator, name="dataset__organizational_creators", curie=DCTERMS.curie('creator'),
                   model_uri=BRC.dataset__organizational_creators, domain=None, range=Optional[Union[Union[dict, BRCOrganization], list[Union[dict, BRCOrganization]]]])

slots.dataset__contributors = Slot(uri=BRC.contributors, name="dataset__contributors", curie=BRC.curie('contributors'),
                   model_uri=BRC.dataset__contributors, domain=None, range=Optional[Union[Union[dict, Contributor], list[Union[dict, Contributor]]]])

slots.dataset__brc = Slot(uri=PROV.wasAttributedTo, name="dataset__brc", curie=PROV.curie('wasAttributedTo'),
                   model_uri=BRC.dataset__brc, domain=None, range=Union[str, "BRCEnum"])

slots.dataset__additional_brcs = Slot(uri=PROV.wasAttributedTo, name="dataset__additional_brcs", curie=PROV.curie('wasAttributedTo'),
                   model_uri=BRC.dataset__additional_brcs, domain=None, range=Optional[Union[Union[str, "BRCEnum"], list[Union[str, "BRCEnum"]]]])

slots.dataset__repository = Slot(uri=BRC.repository, name="dataset__repository", curie=BRC.curie('repository'),
                   model_uri=BRC.dataset__repository, domain=None, range=Optional[Union[str, "RepositoryEnum"]])

slots.dataset__bibliographicCitation = Slot(uri=DCTERMS.bibliographicCitation, name="dataset__bibliographicCitation", curie=DCTERMS.curie('bibliographicCitation'),
                   model_uri=BRC.dataset__bibliographicCitation, domain=None, range=Optional[Union[str, URI]])

slots.dataset__identifier = Slot(uri=SCHEMA.identifier, name="dataset__identifier", curie=SCHEMA.curie('identifier'),
                   model_uri=BRC.dataset__identifier, domain=None, range=str)

slots.dataset__product_type = Slot(uri=BRC.product_type, name="dataset__product_type", curie=BRC.curie('product_type'),
                   model_uri=BRC.dataset__product_type, domain=None, range=Optional[Union[str, "ProductTypeEnum"]])

slots.dataset__product_type_other = Slot(uri=BRC.product_type_other, name="dataset__product_type_other", curie=BRC.curie('product_type_other'),
                   model_uri=BRC.dataset__product_type_other, domain=None, range=Optional[str],
                   pattern=re.compile(r'^.{1,200}$'))

slots.dataset__has_related_ids = Slot(uri=BRC.has_related_ids, name="dataset__has_related_ids", curie=BRC.curie('has_related_ids'),
                   model_uri=BRC.dataset__has_related_ids, domain=None, range=Optional[Union[Union[str, URIorCURIE], list[Union[str, URIorCURIE]]]])

slots.dataset__species = Slot(uri=BRC.species, name="dataset__species", curie=BRC.curie('species'),
                   model_uri=BRC.dataset__species, domain=None, range=Optional[Union[Union[dict, Organism], list[Union[dict, Organism]]]])

slots.dataset__plasmid_features = Slot(uri=BRC.plasmid_features, name="dataset__plasmid_features", curie=BRC.curie('plasmid_features'),
                   model_uri=BRC.dataset__plasmid_features, domain=None, range=Optional[Union[Union[dict, Plasmid], list[Union[dict, Plasmid]]]])

slots.dataset__analysisType = Slot(uri=BRC.analysisType, name="dataset__analysisType", curie=BRC.curie('analysisType'),
                   model_uri=BRC.dataset__analysisType, domain=None, range=Optional[str])

slots.dataset__datasetType = Slot(uri=BRC.datasetType, name="dataset__datasetType", curie=BRC.curie('datasetType'),
                   model_uri=BRC.dataset__datasetType, domain=None, range=Optional[Union[str, "DatasetTypeCodes"]])

slots.dataset__topic = Slot(uri=BRC.topic, name="dataset__topic", curie=BRC.curie('topic'),
                   model_uri=BRC.dataset__topic, domain=None, range=Union[Union[str, "DatasetTopicEnum"], list[Union[str, "DatasetTopicEnum"]]])

slots.dataset__theme = Slot(uri=BRC.theme, name="dataset__theme", curie=BRC.curie('theme'),
                   model_uri=BRC.dataset__theme, domain=None, range=Optional[Union[Union[str, "DatasetThemeEnum"], list[Union[str, "DatasetThemeEnum"]]]])

slots.dataset__category = Slot(uri=BRC.category, name="dataset__category", curie=BRC.curie('category'),
                   model_uri=BRC.dataset__category, domain=None, range=Optional[Union[str, list[str]]])

slots.dataset__description = Slot(uri=DCTERMS.description, name="dataset__description", curie=DCTERMS.curie('description'),
                   model_uri=BRC.dataset__description, domain=None, range=Optional[str])

slots.dataset__abstract = Slot(uri=SCHEMA.abstract, name="dataset__abstract", curie=SCHEMA.curie('abstract'),
                   model_uri=BRC.dataset__abstract, domain=None, range=Optional[str])

slots.dataset__relatedItem = Slot(uri=BRC.relatedItem, name="dataset__relatedItem", curie=BRC.curie('relatedItem'),
                   model_uri=BRC.dataset__relatedItem, domain=None, range=Optional[Union[Union[dict, RelatedItem], list[Union[dict, RelatedItem]]]])

slots.dataset__keywords = Slot(uri=DCAT.keyword, name="dataset__keywords", curie=DCAT.curie('keyword'),
                   model_uri=BRC.dataset__keywords, domain=None, range=Optional[Union[str, list[str]]])

slots.dataset__ontology_annotations = Slot(uri=DCTERMS.subject, name="dataset__ontology_annotations", curie=DCTERMS.curie('subject'),
                   model_uri=BRC.dataset__ontology_annotations, domain=None, range=Optional[Union[dict[Union[str, OntologyAnnotationTermId], Union[dict, OntologyAnnotation]], list[Union[dict, OntologyAnnotation]]]])

slots.dataset__datasetName = Slot(uri=BRC.datasetName, name="dataset__datasetName", curie=BRC.curie('datasetName'),
                   model_uri=BRC.dataset__datasetName, domain=None, range=Optional[str])

slots.dataset__funding = Slot(uri=BRC.funding, name="dataset__funding", curie=BRC.curie('funding'),
                   model_uri=BRC.dataset__funding, domain=None, range=Optional[Union[Union[dict, Funding], list[Union[dict, Funding]]]])

slots.dataset__dataset_url = Slot(uri=SCHEMA.url, name="dataset__dataset_url", curie=SCHEMA.curie('url'),
                   model_uri=BRC.dataset__dataset_url, domain=None, range=Optional[Union[str, URI]])

slots.dataset__issue = Slot(uri=BRC.issue, name="dataset__issue", curie=BRC.curie('issue'),
                   model_uri=BRC.dataset__issue, domain=None, range=Optional[str])

slots.dataset__journal_license_url = Slot(uri=BRC.journal_license_url, name="dataset__journal_license_url", curie=BRC.curie('journal_license_url'),
                   model_uri=BRC.dataset__journal_license_url, domain=None, range=Optional[str])

slots.dataset__journal_name = Slot(uri=BRC.journal_name, name="dataset__journal_name", curie=BRC.curie('journal_name'),
                   model_uri=BRC.dataset__journal_name, domain=None, range=Optional[str])

slots.dataset__journal_open_access_flag = Slot(uri=BRC.journal_open_access_flag, name="dataset__journal_open_access_flag", curie=BRC.curie('journal_open_access_flag'),
                   model_uri=BRC.dataset__journal_open_access_flag, domain=None, range=Optional[str])

slots.dataset__journal_type = Slot(uri=BRC.journal_type, name="dataset__journal_type", curie=BRC.curie('journal_type'),
                   model_uri=BRC.dataset__journal_type, domain=None, range=Optional[str])

slots.dataset__journal_issn = Slot(uri=BRC.journal_issn, name="dataset__journal_issn", curie=BRC.curie('journal_issn'),
                   model_uri=BRC.dataset__journal_issn, domain=None, range=Optional[str])

slots.dataset__volume = Slot(uri=BRC.volume, name="dataset__volume", curie=BRC.curie('volume'),
                   model_uri=BRC.dataset__volume, domain=None, range=Optional[str])

slots.dataset__publication_date_text = Slot(uri=BRC.publication_date_text, name="dataset__publication_date_text", curie=BRC.curie('publication_date_text'),
                   model_uri=BRC.dataset__publication_date_text, domain=None, range=Optional[str])

slots.dataset__publisher_information = Slot(uri=BRC.publisher_information, name="dataset__publisher_information", curie=BRC.curie('publisher_information'),
                   model_uri=BRC.dataset__publisher_information, domain=None, range=Optional[str])

slots.dataset__country_publication_code = Slot(uri=BRC.country_publication_code, name="dataset__country_publication_code", curie=BRC.curie('country_publication_code'),
                   model_uri=BRC.dataset__country_publication_code, domain=None, range=Optional[str])

slots.dataset__country_publication = Slot(uri=BRC.country_publication, name="dataset__country_publication", curie=BRC.curie('country_publication'),
                   model_uri=BRC.dataset__country_publication, domain=None, range=Optional[str])

slots.dataset__conference_information = Slot(uri=BRC.conference_information, name="dataset__conference_information", curie=BRC.curie('conference_information'),
                   model_uri=BRC.dataset__conference_information, domain=None, range=Optional[str])

slots.dataset__conference_type = Slot(uri=BRC.conference_type, name="dataset__conference_type", curie=BRC.curie('conference_type'),
                   model_uri=BRC.dataset__conference_type, domain=None, range=Optional[str])

slots.dataset__conference_title = Slot(uri=BRC.conference_title, name="dataset__conference_title", curie=BRC.curie('conference_title'),
                   model_uri=BRC.dataset__conference_title, domain=None, range=Optional[str])

slots.dataset__conference_location = Slot(uri=BRC.conference_location, name="dataset__conference_location", curie=BRC.curie('conference_location'),
                   model_uri=BRC.dataset__conference_location, domain=None, range=Optional[str])

slots.dataset__conference_date = Slot(uri=BRC.conference_date, name="dataset__conference_date", curie=BRC.curie('conference_date'),
                   model_uri=BRC.dataset__conference_date, domain=None, range=Optional[str])

slots.dataset__peer_reviewed_flag = Slot(uri=BRC.peer_reviewed_flag, name="dataset__peer_reviewed_flag", curie=BRC.curie('peer_reviewed_flag'),
                   model_uri=BRC.dataset__peer_reviewed_flag, domain=None, range=Optional[Union[bool, Bool]])

slots.dataset__edition = Slot(uri=BRC.edition, name="dataset__edition", curie=BRC.curie('edition'),
                   model_uri=BRC.dataset__edition, domain=None, range=Optional[str],
                   pattern=re.compile(r'^.{1,10}$'))

slots.dataset__product_size = Slot(uri=BRC.product_size, name="dataset__product_size", curie=BRC.curie('product_size'),
                   model_uri=BRC.dataset__product_size, domain=None, range=Optional[str],
                   pattern=re.compile(r'^.{1,50}$'))

slots.dataset__languages = Slot(uri=DCTERMS.language, name="dataset__languages", curie=DCTERMS.curie('language'),
                   model_uri=BRC.dataset__languages, domain=None, range=Optional[Union[str, list[str]]])

slots.dataset__patent_assignee = Slot(uri=BRC.patent_assignee, name="dataset__patent_assignee", curie=BRC.curie('patent_assignee'),
                   model_uri=BRC.dataset__patent_assignee, domain=None, range=Optional[str])

slots.dataset__patent_file_date = Slot(uri=BRC.patent_file_date, name="dataset__patent_file_date", curie=BRC.curie('patent_file_date'),
                   model_uri=BRC.dataset__patent_file_date, domain=None, range=Optional[Union[str, XSDDate]])

slots.dataset__patent_priority_date = Slot(uri=BRC.patent_priority_date, name="dataset__patent_priority_date", curie=BRC.curie('patent_priority_date'),
                   model_uri=BRC.dataset__patent_priority_date, domain=None, range=Optional[Union[str, XSDDate]])

slots.dataset__code_repository_url = Slot(uri=BRC.code_repository_url, name="dataset__code_repository_url", curie=BRC.curie('code_repository_url'),
                   model_uri=BRC.dataset__code_repository_url, domain=None, range=Optional[Union[str, URI]])

slots.dataset__programming_languages = Slot(uri=BRC.programming_languages, name="dataset__programming_languages", curie=BRC.curie('programming_languages'),
                   model_uri=BRC.dataset__programming_languages, domain=None, range=Optional[Union[str, list[str]]])

slots.dataset__licenses = Slot(uri=BRC.licenses, name="dataset__licenses", curie=BRC.curie('licenses'),
                   model_uri=BRC.dataset__licenses, domain=None, range=Optional[Union[str, list[str]]])

slots.dataset__software_version = Slot(uri=BRC.software_version, name="dataset__software_version", curie=BRC.curie('software_version'),
                   model_uri=BRC.dataset__software_version, domain=None, range=Optional[str])

slots.dataset__media = Slot(uri=BRC.media, name="dataset__media", curie=BRC.curie('media'),
                   model_uri=BRC.dataset__media, domain=None, range=Optional[Union[Union[dict, MediaSet], list[Union[dict, MediaSet]]]])

slots.dataset__geolocations = Slot(uri=DCTERMS.spatial, name="dataset__geolocations", curie=DCTERMS.curie('spatial'),
                   model_uri=BRC.dataset__geolocations, domain=None, range=Optional[Union[Union[dict, Geolocation], list[Union[dict, Geolocation]]]])

slots.individual__name = Slot(uri=SCHEMA.name, name="individual__name", curie=SCHEMA.curie('name'),
                   model_uri=BRC.individual__name, domain=None, range=Optional[str])

slots.individual__email = Slot(uri=SCHEMA.email, name="individual__email", curie=SCHEMA.curie('email'),
                   model_uri=BRC.individual__email, domain=None, range=Optional[str])

slots.individual__primaryContact = Slot(uri=BRC.primaryContact, name="individual__primaryContact", curie=BRC.curie('primaryContact'),
                   model_uri=BRC.individual__primaryContact, domain=None, range=Optional[Union[bool, Bool]])

slots.individual__affiliation = Slot(uri=BRC.affiliation, name="individual__affiliation", curie=BRC.curie('affiliation'),
                   model_uri=BRC.individual__affiliation, domain=None, range=Optional[str])

slots.individual__affiliations = Slot(uri=BRC.affiliations, name="individual__affiliations", curie=BRC.curie('affiliations'),
                   model_uri=BRC.individual__affiliations, domain=None, range=Optional[Union[Union[dict, BRCOrganization], list[Union[dict, BRCOrganization]]]])

slots.individual__orcid = Slot(uri=BRC.orcid, name="individual__orcid", curie=BRC.curie('orcid'),
                   model_uri=BRC.individual__orcid, domain=None, range=Optional[Union[str, URIorCURIE]])

slots.individual__individual_roles = Slot(uri=BRC.individual_roles, name="individual__individual_roles", curie=BRC.curie('individual_roles'),
                   model_uri=BRC.individual__individual_roles, domain=None, range=Optional[Union[Union[str, "IndividualRoleEnum"], list[Union[str, "IndividualRoleEnum"]]]])

slots.ontologyAnnotation__term_id = Slot(uri=BRC.term_id, name="ontologyAnnotation__term_id", curie=BRC.curie('term_id'),
                   model_uri=BRC.ontologyAnnotation__term_id, domain=None, range=URIRef)

slots.ontologyAnnotation__preferred_name = Slot(uri=SKOS.prefLabel, name="ontologyAnnotation__preferred_name", curie=SKOS.curie('prefLabel'),
                   model_uri=BRC.ontologyAnnotation__preferred_name, domain=None, range=str)

slots.ontologyAnnotation__canonical_name = Slot(uri=RDFS.label, name="ontologyAnnotation__canonical_name", curie=RDFS.curie('label'),
                   model_uri=BRC.ontologyAnnotation__canonical_name, domain=None, range=str)

slots.contributor__contributorType = Slot(uri=BRC.contributorType, name="contributor__contributorType", curie=BRC.curie('contributorType'),
                   model_uri=BRC.contributor__contributorType, domain=None, range=Optional[Union[str, "ContributorTypeCodes"]])

slots.funding__fundingOrganization = Slot(uri=BRC.fundingOrganization, name="funding__fundingOrganization", curie=BRC.curie('fundingOrganization'),
                   model_uri=BRC.funding__fundingOrganization, domain=None, range=Optional[Union[dict, BRCOrganization]])

slots.funding__awardNumber = Slot(uri=BRC.awardNumber, name="funding__awardNumber", curie=BRC.curie('awardNumber'),
                   model_uri=BRC.funding__awardNumber, domain=None, range=Optional[str])

slots.funding__awardTitle = Slot(uri=BRC.awardTitle, name="funding__awardTitle", curie=BRC.curie('awardTitle'),
                   model_uri=BRC.funding__awardTitle, domain=None, range=Optional[str])

slots.funding__awardURI = Slot(uri=BRC.awardURI, name="funding__awardURI", curie=BRC.curie('awardURI'),
                   model_uri=BRC.funding__awardURI, domain=None, range=Optional[Union[str, URIorCURIE]])

slots.bRCOrganization__organizationName = Slot(uri=SCHEMA.name, name="bRCOrganization__organizationName", curie=SCHEMA.curie('name'),
                   model_uri=BRC.bRCOrganization__organizationName, domain=None, range=Optional[str])

slots.bRCOrganization__parentOrganization = Slot(uri=BRC.parentOrganization, name="bRCOrganization__parentOrganization", curie=BRC.curie('parentOrganization'),
                   model_uri=BRC.bRCOrganization__parentOrganization, domain=None, range=Optional[Union[dict, BRCOrganization]])

slots.bRCOrganization__wikidata_id = Slot(uri=BRC.wikidata_id, name="bRCOrganization__wikidata_id", curie=BRC.curie('wikidata_id'),
                   model_uri=BRC.bRCOrganization__wikidata_id, domain=None, range=Optional[Union[str, WikidataIdentifier]])

slots.bRCOrganization__ror_id = Slot(uri=BRC.ror_id, name="bRCOrganization__ror_id", curie=BRC.curie('ror_id'),
                   model_uri=BRC.bRCOrganization__ror_id, domain=None, range=Optional[Union[str, RorIdentifier]])

slots.organism__scientificName = Slot(uri=BRC.scientificName, name="organism__scientificName", curie=BRC.curie('scientificName'),
                   model_uri=BRC.organism__scientificName, domain=None, range=Optional[str])

slots.organism__NCBITaxID = Slot(uri=BRC.NCBITaxID, name="organism__NCBITaxID", curie=BRC.curie('NCBITaxID'),
                   model_uri=BRC.organism__NCBITaxID, domain=None, range=Optional[int])

slots.organism__taxon_ids = Slot(uri=BRC.taxon_ids, name="organism__taxon_ids", curie=BRC.curie('taxon_ids'),
                   model_uri=BRC.organism__taxon_ids, domain=None, range=Optional[Union[str, list[str]]],
                   pattern=re.compile(r'^(GOLD:G[a-z][0-9]+|IMG\.TAXON:[0-9]+)$'))

slots.organism__strains = Slot(uri=BRC.strains, name="organism__strains", curie=BRC.curie('strains'),
                   model_uri=BRC.organism__strains, domain=None, range=Optional[Union[str, list[str]]])

slots.plasmid__id = Slot(uri=BRC.id, name="plasmid__id", curie=BRC.curie('id'),
                   model_uri=BRC.plasmid__id, domain=None, range=Optional[str])

slots.plasmid__description = Slot(uri=BRC.description, name="plasmid__description", curie=BRC.curie('description'),
                   model_uri=BRC.plasmid__description, domain=None, range=Optional[str])

slots.plasmid__backbone = Slot(uri=BRC.backbone, name="plasmid__backbone", curie=BRC.curie('backbone'),
                   model_uri=BRC.plasmid__backbone, domain=None, range=Optional[str])

slots.plasmid__host = Slot(uri=BRC.host, name="plasmid__host", curie=BRC.curie('host'),
                   model_uri=BRC.plasmid__host, domain=None, range=Optional[Union[dict, Organism]])

slots.plasmid__ori = Slot(uri=BRC.ori, name="plasmid__ori", curie=BRC.curie('ori'),
                   model_uri=BRC.plasmid__ori, domain=None, range=Optional[str])

slots.plasmid__promoters = Slot(uri=BRC.promoters, name="plasmid__promoters", curie=BRC.curie('promoters'),
                   model_uri=BRC.plasmid__promoters, domain=None, range=Optional[Union[str, list[str]]])

slots.plasmid__replicates_in = Slot(uri=BRC.replicates_in, name="plasmid__replicates_in", curie=BRC.curie('replicates_in'),
                   model_uri=BRC.plasmid__replicates_in, domain=None, range=Optional[Union[Union[dict, Organism], list[Union[dict, Organism]]]])

slots.plasmid__selection_markers = Slot(uri=BRC.selection_markers, name="plasmid__selection_markers", curie=BRC.curie('selection_markers'),
                   model_uri=BRC.plasmid__selection_markers, domain=None, range=Optional[Union[str, list[str]]])

slots.relatedItem__title = Slot(uri=DCTERMS.title, name="relatedItem__title", curie=DCTERMS.curie('title'),
                   model_uri=BRC.relatedItem__title, domain=None, range=Optional[str])

slots.relatedItem__relatedItemType = Slot(uri=BRC.relatedItemType, name="relatedItem__relatedItemType", curie=BRC.curie('relatedItemType'),
                   model_uri=BRC.relatedItem__relatedItemType, domain=None, range=Optional[Union[str, "CitedItemType"]])

slots.relatedItem__relatedItemIdentifier = Slot(uri=BRC.relatedItemIdentifier, name="relatedItem__relatedItemIdentifier", curie=BRC.curie('relatedItemIdentifier'),
                   model_uri=BRC.relatedItem__relatedItemIdentifier, domain=None, range=Optional[Union[str, URIorCURIE]])

slots.mediaSet__media_id = Slot(uri=BRC.media_id, name="mediaSet__media_id", curie=BRC.curie('media_id'),
                   model_uri=BRC.mediaSet__media_id, domain=None, range=Optional[int])

slots.mediaSet__revision = Slot(uri=BRC.revision, name="mediaSet__revision", curie=BRC.curie('revision'),
                   model_uri=BRC.mediaSet__revision, domain=None, range=Optional[int])

slots.mediaSet__access_limitations = Slot(uri=BRC.access_limitations, name="mediaSet__access_limitations", curie=BRC.curie('access_limitations'),
                   model_uri=BRC.mediaSet__access_limitations, domain=None, range=Optional[Union[str, list[str]]])

slots.mediaSet__osti_id = Slot(uri=BRC.osti_id, name="mediaSet__osti_id", curie=BRC.curie('osti_id'),
                   model_uri=BRC.mediaSet__osti_id, domain=None, range=Optional[int])

slots.mediaSet__document_page_count = Slot(uri=BRC.document_page_count, name="mediaSet__document_page_count", curie=BRC.curie('document_page_count'),
                   model_uri=BRC.mediaSet__document_page_count, domain=None, range=Optional[int])

slots.mediaSet__mime_type = Slot(uri=BRC.mime_type, name="mediaSet__mime_type", curie=BRC.curie('mime_type'),
                   model_uri=BRC.mediaSet__mime_type, domain=None, range=Optional[str])

slots.mediaSet__media_title = Slot(uri=BRC.media_title, name="mediaSet__media_title", curie=BRC.curie('media_title'),
                   model_uri=BRC.mediaSet__media_title, domain=None, range=Optional[str])

slots.mediaSet__media_source = Slot(uri=BRC.media_source, name="mediaSet__media_source", curie=BRC.curie('media_source'),
                   model_uri=BRC.mediaSet__media_source, domain=None, range=Optional[str])

slots.mediaSet__date_added = Slot(uri=BRC.date_added, name="mediaSet__date_added", curie=BRC.curie('date_added'),
                   model_uri=BRC.mediaSet__date_added, domain=None, range=Optional[Union[str, XSDDateTime]])

slots.mediaSet__date_updated = Slot(uri=BRC.date_updated, name="mediaSet__date_updated", curie=BRC.curie('date_updated'),
                   model_uri=BRC.mediaSet__date_updated, domain=None, range=Optional[Union[str, XSDDateTime]])

slots.mediaSet__date_valid_end = Slot(uri=BRC.date_valid_end, name="mediaSet__date_valid_end", curie=BRC.curie('date_valid_end'),
                   model_uri=BRC.mediaSet__date_valid_end, domain=None, range=Optional[Union[str, XSDDateTime]])

slots.mediaSet__files = Slot(uri=BRC.files, name="mediaSet__files", curie=BRC.curie('files'),
                   model_uri=BRC.mediaSet__files, domain=None, range=Optional[Union[Union[dict, MediaFile], list[Union[dict, MediaFile]]]])

slots.mediaFile__media_file_id = Slot(uri=BRC.media_file_id, name="mediaFile__media_file_id", curie=BRC.curie('media_file_id'),
                   model_uri=BRC.mediaFile__media_file_id, domain=None, range=Optional[int])

slots.mediaFile__media_id = Slot(uri=BRC.media_id, name="mediaFile__media_id", curie=BRC.curie('media_id'),
                   model_uri=BRC.mediaFile__media_id, domain=None, range=Optional[int])

slots.mediaFile__checksum = Slot(uri=BRC.checksum, name="mediaFile__checksum", curie=BRC.curie('checksum'),
                   model_uri=BRC.mediaFile__checksum, domain=None, range=Optional[str])

slots.mediaFile__revision = Slot(uri=BRC.revision, name="mediaFile__revision", curie=BRC.curie('revision'),
                   model_uri=BRC.mediaFile__revision, domain=None, range=Optional[int])

slots.mediaFile__parent_media_file_id = Slot(uri=BRC.parent_media_file_id, name="mediaFile__parent_media_file_id", curie=BRC.curie('parent_media_file_id'),
                   model_uri=BRC.mediaFile__parent_media_file_id, domain=None, range=Optional[int])

slots.mediaFile__media_type = Slot(uri=BRC.media_type, name="mediaFile__media_type", curie=BRC.curie('media_type'),
                   model_uri=BRC.mediaFile__media_type, domain=None, range=Optional[str])

slots.mediaFile__url = Slot(uri=BRC.url, name="mediaFile__url", curie=BRC.curie('url'),
                   model_uri=BRC.mediaFile__url, domain=None, range=Optional[str])

slots.mediaFile__mime_type = Slot(uri=BRC.mime_type, name="mediaFile__mime_type", curie=BRC.curie('mime_type'),
                   model_uri=BRC.mediaFile__mime_type, domain=None, range=Optional[str])

slots.mediaFile__media_source = Slot(uri=BRC.media_source, name="mediaFile__media_source", curie=BRC.curie('media_source'),
                   model_uri=BRC.mediaFile__media_source, domain=None, range=Optional[str])

slots.mediaFile__file_size_bytes = Slot(uri=BRC.file_size_bytes, name="mediaFile__file_size_bytes", curie=BRC.curie('file_size_bytes'),
                   model_uri=BRC.mediaFile__file_size_bytes, domain=None, range=Optional[int])

slots.mediaFile__duration_seconds = Slot(uri=BRC.duration_seconds, name="mediaFile__duration_seconds", curie=BRC.curie('duration_seconds'),
                   model_uri=BRC.mediaFile__duration_seconds, domain=None, range=Optional[int])

slots.mediaFile__document_page_count = Slot(uri=BRC.document_page_count, name="mediaFile__document_page_count", curie=BRC.curie('document_page_count'),
                   model_uri=BRC.mediaFile__document_page_count, domain=None, range=Optional[int])

slots.mediaFile__subtitle_tracks = Slot(uri=BRC.subtitle_tracks, name="mediaFile__subtitle_tracks", curie=BRC.curie('subtitle_tracks'),
                   model_uri=BRC.mediaFile__subtitle_tracks, domain=None, range=Optional[int])

slots.mediaFile__video_tracks = Slot(uri=BRC.video_tracks, name="mediaFile__video_tracks", curie=BRC.curie('video_tracks'),
                   model_uri=BRC.mediaFile__video_tracks, domain=None, range=Optional[int])

slots.mediaFile__pdf_version = Slot(uri=BRC.pdf_version, name="mediaFile__pdf_version", curie=BRC.curie('pdf_version'),
                   model_uri=BRC.mediaFile__pdf_version, domain=None, range=Optional[str])

slots.mediaFile__pdfa_conformance = Slot(uri=BRC.pdfa_conformance, name="mediaFile__pdfa_conformance", curie=BRC.curie('pdfa_conformance'),
                   model_uri=BRC.mediaFile__pdfa_conformance, domain=None, range=Optional[str])

slots.mediaFile__pdfa_part = Slot(uri=BRC.pdfa_part, name="mediaFile__pdfa_part", curie=BRC.curie('pdfa_part'),
                   model_uri=BRC.mediaFile__pdfa_part, domain=None, range=Optional[str])

slots.mediaFile__pdfua_part = Slot(uri=BRC.pdfua_part, name="mediaFile__pdfua_part", curie=BRC.curie('pdfua_part'),
                   model_uri=BRC.mediaFile__pdfua_part, domain=None, range=Optional[str])

slots.mediaFile__date_file_added = Slot(uri=BRC.date_file_added, name="mediaFile__date_file_added", curie=BRC.curie('date_file_added'),
                   model_uri=BRC.mediaFile__date_file_added, domain=None, range=Optional[Union[str, XSDDateTime]])

slots.mediaFile__date_file_updated = Slot(uri=BRC.date_file_updated, name="mediaFile__date_file_updated", curie=BRC.curie('date_file_updated'),
                   model_uri=BRC.mediaFile__date_file_updated, domain=None, range=Optional[Union[str, XSDDateTime]])

slots.geolocation__geolocation_type = Slot(uri=BRC.geolocation_type, name="geolocation__geolocation_type", curie=BRC.curie('geolocation_type'),
                   model_uri=BRC.geolocation__geolocation_type, domain=None, range=Optional[Union[str, "GeolocationTypeEnum"]])

slots.geolocation__label = Slot(uri=RDFS.label, name="geolocation__label", curie=RDFS.curie('label'),
                   model_uri=BRC.geolocation__label, domain=None, range=Optional[str])

slots.geolocation__points = Slot(uri=BRC.points, name="geolocation__points", curie=BRC.curie('points'),
                   model_uri=BRC.geolocation__points, domain=None, range=Union[Union[dict, GeoPoint], list[Union[dict, GeoPoint]]])

slots.geolocation__horizontal_accuracy = Slot(uri=BRC.horizontal_accuracy, name="geolocation__horizontal_accuracy", curie=BRC.curie('horizontal_accuracy'),
                   model_uri=BRC.geolocation__horizontal_accuracy, domain=None, range=Optional[float])

slots.geolocation__vertical_accuracy = Slot(uri=BRC.vertical_accuracy, name="geolocation__vertical_accuracy", curie=BRC.curie('vertical_accuracy'),
                   model_uri=BRC.geolocation__vertical_accuracy, domain=None, range=Optional[float])

slots.geoPoint__latitude = Slot(uri=SCHEMA.latitude, name="geoPoint__latitude", curie=SCHEMA.curie('latitude'),
                   model_uri=BRC.geoPoint__latitude, domain=None, range=float)

slots.geoPoint__longitude = Slot(uri=SCHEMA.longitude, name="geoPoint__longitude", curie=SCHEMA.curie('longitude'),
                   model_uri=BRC.geoPoint__longitude, domain=None, range=float)

slots.geoPoint__altitude = Slot(uri=BRC.altitude, name="geoPoint__altitude", curie=BRC.curie('altitude'),
                   model_uri=BRC.geoPoint__altitude, domain=None, range=Optional[float])
