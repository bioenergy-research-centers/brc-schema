-- # Class: DatasetCollection Description: Container class for defining a collection of research products: datasets and publications. The class and its datasets slot keep their historical names for compatibility with existing data feeds.
--     * Slot: id
--     * Slot: schema_version Description: Version of the schema used for the collection.
-- # Class: Dataset Description: A research product from a Bioenergy Research Center, with its metadata. Most are datasets: bodies of structured information describing some topic or topics of interest. A record may instead describe a publication, such as a journal article, report, or thesis, or software (code). As in an OSTI E-Link 2.0 record, the product_type slot tells them apart: a record with no product_type, or with product_type DA, is a dataset; SW is software; and any other product_type is a publication or other non-dataset product. The class keeps the name Dataset for compatibility with existing data feeds.
--     * Slot: uid
--     * Slot: id Description: Unique identifier for the dataset, assigned prior to inclusion in bioenergy.org.
--     * Slot: active Description: Indicates whether the dataset is active or inactive. This is a boolean field - true indicates active, false indicates inactive.
--     * Slot: alert Description: Indicates whether availability of the dataset has encountered some inconsistency. This is a boolean field - true indicates alert, false indicates no alert. For example, if we have a Dataset object but the Dataset is missing from its source feed, this should be set to true.
--     * Slot: title Description: The title of the dataset.
--     * Slot: date Description: The date the dataset was created or published.
--     * Slot: brc Description: The primary Bioenergy Research Center affiliation. This is a single BRC name. Legacy datasets from the BioEnergy Science Center (BESC) use CBI, as CBI is BESC's successor.
--     * Slot: repository Description: The repository where the dataset is stored.
--     * Slot: bibliographicCitation Description: Persistent identifier for citing this dataset or publication, given as a URI. Use the DOI as a resolvable URL (https://doi.org/...) where one exists. This is not a formatted citation string. When converting to OSTI, the DOI is taken from this value. The landing page for the record belongs in dataset_url instead.
--     * Slot: identifier Description: Unique identifier for the dataset.
--     * Slot: product_type Description: The type of research product this record describes, using the OSTI E-Link 2.0 product type codes plus SW for software. DA is a dataset; SW is software, such as an entry in DOE CODE; every other value (for example, JA for a journal article or TR for a technical report) is a publication or other non-dataset product. Optional for compatibility with existing data feeds: when absent, the record is a dataset, as if DA were given. A publication may be linked to the datasets it describes, and the reverse, through relatedItem or has_related_ids.
--     * Slot: product_type_other Description: Short description of the product type, required when product_type is OT (Other), for example "Preprint". Matches product_type_other in OSTI E-Link 2.0, which allows up to 200 characters.
--     * Slot: analysisType Description: The type of analysis performed on the dataset.
--     * Slot: datasetType Description: High-level type of the main content of the dataset. Applies only to datasets (product_type DA or absent); this is the dataset sub-type, not the product type.
--     * Slot: description Description: A detailed description of the dataset.
--     * Slot: abstract Description: "A brief abstract summarizing the dataset. This will generally be longer and more detailed than the description but should not exceed a single paragraph."
--     * Slot: datasetName Description: "Name of a overall dataset to which this data entry belongs."
--     * Slot: dataset_url Description: URL of the landing page for this dataset or publication: the page a person should visit to view or obtain it, such as a repository record or a journal article page. This may be the same as the resolved DOI in bibliographicCitation, or a more direct link.
--     * Slot: issue Description: Issue number for a journal or other venue, if applicable.
--     * Slot: journal_license_url Description: URL for information regarding the journal license.
--     * Slot: journal_name Description: Name of the journal publishing this information.
--     * Slot: journal_open_access_flag Description: Indicates whether the journal is open access.
--     * Slot: journal_type Description: Specific sub-type of the journal article.
--     * Slot: journal_issn Description: International Standard Serial Number for the journal, if known.
--     * Slot: volume Description: Volume number for a journal or book, if applicable.
--     * Slot: publication_date_text Description: Textual representation of the publication date, if used.
--     * Slot: publisher_information Description: Publisher-specific information, if applicable.
--     * Slot: country_publication_code Description: Country code for the publication venue, if applicable.
--     * Slot: country_publication Description: Human-readable country of publication, if available.
--     * Slot: conference_information Description: General conference information related to the dataset.
--     * Slot: conference_type Description: Code representing the type of conference-related work.
--     * Slot: conference_title Description: Title of the conference.
--     * Slot: conference_location Description: Location of the conference.
--     * Slot: conference_date Description: Date or date range for the conference.
--     * Slot: peer_reviewed_flag Description: Indicates whether the work was peer reviewed, as for a journal article or conference paper. Leave empty when not known.
--     * Slot: edition Description: Edition of a book or other publication, if applicable.
--     * Slot: product_size Description: Size of the product, such as the page count of a report, thesis, or book. Free text, up to 50 characters, as in OSTI.
--     * Slot: patent_assignee Description: Holder of the property rights to a patent (product_type P or PA).
--     * Slot: patent_file_date Description: Date the patent or patent application was filed with the patent office.
--     * Slot: patent_priority_date Description: Priority date of the patent: the filing date of the earliest application the patent claims priority from.
--     * Slot: code_repository_url Description: URL of the public source code repository for software (product_type SW), such as a GitHub or GitLab project. The landing page for the software belongs in dataset_url.
--     * Slot: software_version Description: Version of the software (product_type SW) that this record describes.
--     * Slot: DatasetCollection_id Description: Autocreated FK slot
-- # Class: Individual Description: An individual involved in the dataset.
--     * Slot: id
--     * Slot: name Description: Name of the individual.
--     * Slot: email Description: Email address of the individual.
--     * Slot: primaryContact Description: Indicates if the individual is a primary contact.
--     * Slot: affiliation Description: Name of the individual's affiliation.
--     * Slot: orcid Description: ORCID for the individual. This should include the full URI with prefix, e.g., https://orcid.org/0000-0002-1825-0097.
--     * Slot: Dataset_uid Description: Autocreated FK slot
-- # Class: OntologyAnnotation Description: A structured reference to an ontology term used to annotate a dataset. This captures both the local display name used in BRC metadata and the canonical label used by the source ontology.
--     * Slot: term_id Description: Ontology term identifier in CURIE format, such as BERVO:8000232.
--     * Slot: preferred_name Description: Preferred display name for this ontology annotation in BRC metadata.
--     * Slot: canonical_name Description: Canonical label used for this term in its source ontology.
--     * Slot: Dataset_uid Description: Autocreated FK slot
-- # Class: Contributor Description: An individual who contributed to the dataset in some manner, not necessarily as an author.
--     * Slot: id
--     * Slot: contributorType Description: The contribution type.
--     * Slot: name Description: Name of the individual.
--     * Slot: email Description: Email address of the individual.
--     * Slot: primaryContact Description: Indicates if the individual is a primary contact.
--     * Slot: affiliation Description: Name of the individual's affiliation.
--     * Slot: orcid Description: ORCID for the individual. This should include the full URI with prefix, e.g., https://orcid.org/0000-0002-1825-0097.
--     * Slot: Dataset_uid Description: Autocreated FK slot
-- # Class: Funding Description: Funding source for the dataset. Each item corresponds to a single award or grant.
--     * Slot: id
--     * Slot: awardNumber Description: Award number from the funding entity.
--     * Slot: awardTitle Description: Title of the award.
--     * Slot: awardURI Description: URI for the award. This may be a DOI. Include prefix.
--     * Slot: fundingOrganization_id Description: Details of the funding entity.
-- # Class: BRCOrganization Description: An organization involved in the dataset, such as a funder, an affiliation, or an organizational author. This may be any organization (a university, national laboratory, consortium, or agency), not only a Bioenergy Research Center. The name denotes that this is the BRC schema's model of an organization, rather than the one defined by OSTI, though the classes are similar.
--     * Slot: id
--     * Slot: organizationName Description: Name of the organization.
--     * Slot: wikidata_id Description: Wikidata identifier for the organization.
--     * Slot: ror_id Description: ROR identifier for the organization.
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: Individual_id Description: Autocreated FK slot
--     * Slot: Contributor_id Description: Autocreated FK slot
--     * Slot: parentOrganization_id Description: Higher-level parent of this organization.
-- # Class: Organism Description: An organism studied in the dataset.
--     * Slot: id
--     * Slot: scientificName Description: Scientific name of the organism.
--     * Slot: NCBITaxID Description: NCBI Taxonomy ID for the organism, as a bare integer (e.g., 3694 for Populus trichocarpa).
-- # Class: Plasmid Description: Description of plasmid or other molecular vector features.
--     * Slot: uid
--     * Slot: id Description: Unique identifier for the plasmid. This must be unique within the dataset.
--     * Slot: description Description: Description of the plasmid, including any relevant features not captured in other fields.
--     * Slot: backbone Description: Name of the backbone of the plasmid, e.g., pUC19.
--     * Slot: ori Description: Origin of replication for the plasmid, e.g., ColE1.
--     * Slot: host_id Description: Host organism for the plasmid, e.g., E. coli. Includes both the scientific name and NCBI Taxonomy ID.
-- # Class: RelatedItem Description: A related publication or item, including cited publications.
--     * Slot: id
--     * Slot: title Description: Title of the related item.
--     * Slot: relatedItemType Description: Type of the related item, e.g., JournalArticle.
--     * Slot: relatedItemIdentifier Description: Identifier or URL for the related item.
-- # Class: MediaSet Description: Metadata about a group of files associated with this dataset. This mirrors the OSTI media-set structure to preserve package-level details.
--     * Slot: id
--     * Slot: media_id Description: Unique identifier for this media set.
--     * Slot: revision Description: Revision number of this media set.
--     * Slot: osti_id Description: OSTI record identifier linked to this media set, if any.
--     * Slot: document_page_count Description: Number of pages detected in the media set, if applicable.
--     * Slot: mime_type Description: MIME type description for the primary media content.
--     * Slot: media_title Description: Optional title for the media set.
--     * Slot: media_source Description: Primary source of the media set.
--     * Slot: date_added Description: Date the media set was first created.
--     * Slot: date_updated Description: Date the media set was most recently modified.
--     * Slot: date_valid_end Description: Date when the media association ended, if applicable.
--     * Slot: Dataset_uid Description: Autocreated FK slot
-- # Class: MediaFile Description: Metadata about a particular file or off-site resource associated with a dataset. This mirrors the OSTI media-file structure to preserve file-level details.
--     * Slot: id
--     * Slot: media_file_id Description: Unique identifier for this media file.
--     * Slot: media_id Description: Identifier of the parent media set.
--     * Slot: checksum Description: Checksum value for the file, if known.
--     * Slot: revision Description: Revision number of this media file.
--     * Slot: parent_media_file_id Description: Identifier of the parent media file, if this file is derived.
--     * Slot: media_type Description: Type code for this media file.
--     * Slot: url Description: Local file name or off-site URL.
--     * Slot: mime_type Description: MIME type describing this media file.
--     * Slot: media_source Description: Method of file production or association.
--     * Slot: file_size_bytes Description: File size in bytes, if applicable.
--     * Slot: duration_seconds Description: Duration in seconds for audio-visual media.
--     * Slot: document_page_count Description: Page count for document-based media, if applicable.
--     * Slot: subtitle_tracks Description: Number of subtitle tracks for audio-visual media.
--     * Slot: video_tracks Description: Number of video tracks for audio-visual media.
--     * Slot: pdf_version Description: PDF version, if this file is a PDF.
--     * Slot: pdfa_conformance Description: PDF/A conformance level, if applicable.
--     * Slot: pdfa_part Description: PDF/A part number, if applicable.
--     * Slot: pdfua_part Description: PDF/UA part number, if applicable.
--     * Slot: date_file_added Description: Date this media file was created.
--     * Slot: date_file_updated Description: Date this media file was last modified.
--     * Slot: MediaSet_id Description: Autocreated FK slot
-- # Class: Geolocation Description: A geographic location associated with a dataset: a single point, a bounding box, or a polygon. Coordinates are WGS 84 decimal degrees. This mirrors the OSTI E-Link 2.0 Geolocation structure, adding optional accuracy values. Many legacy coordinates were backfilled from place names or site descriptions, so leave the accuracy slots empty when the accuracy is not known rather than guessing.
--     * Slot: id
--     * Slot: geolocation_type Description: The shape of this geolocation. Optional, as the shape can be determined from the points: one point is a POINT; two points, the northwest and southeast corners, are a BOX; four or more points are a POLYGON. A POLYGON should begin and end on the same point, so that the shape is closed.
--     * Slot: label Description: Place name for this location or set of points.
--     * Slot: horizontal_accuracy Description: Horizontal accuracy of the coordinates, in meters: the radius within which the true location is expected to lie. Applies to every point in this geolocation. Not part of the OSTI schema, so it is not carried over to OSTI records.
--     * Slot: vertical_accuracy Description: Vertical accuracy of the altitude values, in meters. Applies to every point in this geolocation that has an altitude. Not part of the OSTI schema, so it is not carried over to OSTI records.
--     * Slot: Dataset_uid Description: Autocreated FK slot
-- # Class: GeoPoint Description: A single geographic point, in WGS 84 decimal degrees, with an optional altitude. Mirrors the point structure of OSTI E-Link 2.0, which has latitude and longitude only.
--     * Slot: id
--     * Slot: latitude Description: Latitude in decimal degrees (WGS 84), from -90 to 90 inclusive. Positive values are north of the equator.
--     * Slot: longitude Description: Longitude in decimal degrees (WGS 84), from -180 to 180 inclusive. Positive values are east of the prime meridian.
--     * Slot: altitude Description: Altitude in meters above mean sea level. Negative values are below sea level. Not part of the OSTI schema, so it is not carried over to OSTI records.
--     * Slot: Geolocation_id Description: Autocreated FK slot
-- # Class: Dataset_additional_brcs
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: additional_brcs Description: Additional Bioenergy Research Center affiliations. This is a list of one or more additional BRC names, for instances in which the dataset is associated with multiple centers.
-- # Class: Dataset_has_related_ids
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: has_related_ids Description: "Related identifiers for the dataset. These should be identifiers to records in other repositories, and these records may be the same data or components of the dataset."
-- # Class: Dataset_species
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: species_id Description: Species information for the organism(s) studied.
-- # Class: Dataset_plasmid_features
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: plasmid_features_uid Description: Description of plasmid features, if applicable. This is a multivalued field.
-- # Class: Dataset_topic
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: topic Description: High-level topic area for the dataset. This is specific to the BRCs and is not intended to be an exhaustive list of topics.
-- # Class: Dataset_theme
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: theme Description: High-level theme areas for the dataset. This is specific to the research themes of the BRCs.
-- # Class: Dataset_category
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: category Description: Category of the dataset. This is specific to the BRCs and is not intended to be an exhaustive list of categories.
-- # Class: Dataset_relatedItem
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: relatedItem_id Description: Related publications or items.
-- # Class: Dataset_keywords
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: keywords Description: Keywords associated with the dataset.
-- # Class: Dataset_funding
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: funding_id Description: Funding source(s) for the dataset.
-- # Class: Dataset_languages
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: languages Description: Languages of the dataset or publication, by name or code, as given in the OSTI record.
-- # Class: Dataset_programming_languages
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: programming_languages Description: Programming languages the software (product_type SW) is written in, as named by its source, such as DOE CODE.
-- # Class: Dataset_licenses
--     * Slot: Dataset_uid Description: Autocreated FK slot
--     * Slot: licenses Description: Licenses under which the software (product_type SW) is released, by name or SPDX identifier, as given by its source, such as DOE CODE.
-- # Class: Individual_individual_roles
--     * Slot: Individual_id Description: Autocreated FK slot
--     * Slot: individual_roles Description: Roles this individual holds for the dataset, such as first author, contributing author, or corresponding author. More than one individual may hold the same role (e.g., co-first authors), and one individual may hold several roles (e.g., a first author who is also the corresponding author). When no creator is explicitly marked FirstAuthor, the first creator in the list is taken to be the first author. These roles have no equivalent in the OSTI E-Link 2.0 schema, so they are not carried over to OSTI records; author order is preserved there through list order.
-- # Class: Contributor_individual_roles
--     * Slot: Contributor_id Description: Autocreated FK slot
--     * Slot: individual_roles Description: Roles this individual holds for the dataset, such as first author, contributing author, or corresponding author. More than one individual may hold the same role (e.g., co-first authors), and one individual may hold several roles (e.g., a first author who is also the corresponding author). When no creator is explicitly marked FirstAuthor, the first creator in the list is taken to be the first author. These roles have no equivalent in the OSTI E-Link 2.0 schema, so they are not carried over to OSTI records; author order is preserved there through list order.
-- # Class: Organism_taxon_ids
--     * Slot: Organism_id Description: Autocreated FK slot
--     * Slot: taxon_ids Description: Taxonomic or genome identifiers for the organism from sources other than NCBI Taxonomy, as CURIEs. Supported prefixes are GOLD (JGI Genomes OnLine Database IDs, e.g., GOLD:Gp0004954; organism IDs begin with Go, sequencing project IDs with Gp) and IMG.TAXON (JGI IMG taxon OIDs, which are integers). Use NCBITaxID for NCBI Taxonomy identifiers.
-- # Class: Organism_strains
--     * Slot: Organism_id Description: Autocreated FK slot
--     * Slot: strains Description: Name of one or more strains of the organism.
-- # Class: Plasmid_promoters
--     * Slot: Plasmid_uid Description: Autocreated FK slot
--     * Slot: promoters Description: Promoters for the plasmid, e.g., T7.
-- # Class: Plasmid_replicates_in
--     * Slot: Plasmid_uid Description: Autocreated FK slot
--     * Slot: replicates_in_id Description: Organism(s) in which the plasmid replicates. Includes both the scientific name and NCBI Taxonomy ID.
-- # Class: Plasmid_selection_markers
--     * Slot: Plasmid_uid Description: Autocreated FK slot
--     * Slot: selection_markers Description: Selection markers for the plasmid, e.g, kan.
-- # Class: MediaSet_access_limitations
--     * Slot: MediaSet_id Description: Autocreated FK slot
--     * Slot: access_limitations Description: Access limitation codes associated with this media set.

CREATE TABLE "DatasetCollection" (
	id INTEGER NOT NULL,
	schema_version TEXT,
	PRIMARY KEY (id)
);
CREATE INDEX "ix_DatasetCollection_id" ON "DatasetCollection" (id);

CREATE TABLE "Organism" (
	id INTEGER NOT NULL,
	"scientificName" TEXT,
	"NCBITaxID" INTEGER,
	PRIMARY KEY (id)
);
CREATE INDEX "ix_Organism_id" ON "Organism" (id);

CREATE TABLE "RelatedItem" (
	id INTEGER NOT NULL,
	title TEXT,
	"relatedItemType" VARCHAR(14),
	"relatedItemIdentifier" TEXT,
	PRIMARY KEY (id)
);
CREATE INDEX "ix_RelatedItem_id" ON "RelatedItem" (id);

CREATE TABLE "Dataset" (
	uid INTEGER NOT NULL,
	id TEXT,
	active BOOLEAN,
	alert BOOLEAN,
	title TEXT NOT NULL,
	date DATE NOT NULL,
	brc VARCHAR(5) NOT NULL,
	repository VARCHAR(42),
	"bibliographicCitation" TEXT,
	identifier TEXT NOT NULL,
	product_type VARCHAR(2),
	product_type_other TEXT,
	"analysisType" TEXT,
	"datasetType" VARCHAR(2),
	description TEXT,
	abstract TEXT,
	"datasetName" TEXT,
	dataset_url TEXT,
	issue TEXT,
	journal_license_url TEXT,
	journal_name TEXT,
	journal_open_access_flag TEXT,
	journal_type TEXT,
	journal_issn TEXT,
	volume TEXT,
	publication_date_text TEXT,
	publisher_information TEXT,
	country_publication_code TEXT,
	country_publication TEXT,
	conference_information TEXT,
	conference_type TEXT,
	conference_title TEXT,
	conference_location TEXT,
	conference_date TEXT,
	peer_reviewed_flag BOOLEAN,
	edition TEXT,
	product_size TEXT,
	patent_assignee TEXT,
	patent_file_date DATE,
	patent_priority_date DATE,
	code_repository_url TEXT,
	software_version TEXT,
	"DatasetCollection_id" INTEGER,
	PRIMARY KEY (uid),
	FOREIGN KEY("DatasetCollection_id") REFERENCES "DatasetCollection" (id)
);
CREATE INDEX "ix_Dataset_uid" ON "Dataset" (uid);

CREATE TABLE "Plasmid" (
	uid INTEGER NOT NULL,
	id TEXT,
	description TEXT,
	backbone TEXT,
	ori TEXT,
	host_id INTEGER,
	PRIMARY KEY (uid),
	FOREIGN KEY(host_id) REFERENCES "Organism" (id)
);
CREATE INDEX "ix_Plasmid_uid" ON "Plasmid" (uid);

CREATE TABLE "Organism_taxon_ids" (
	"Organism_id" INTEGER,
	taxon_ids TEXT,
	PRIMARY KEY ("Organism_id", taxon_ids),
	FOREIGN KEY("Organism_id") REFERENCES "Organism" (id)
);
CREATE INDEX "ix_Organism_taxon_ids_taxon_ids" ON "Organism_taxon_ids" (taxon_ids);
CREATE INDEX "ix_Organism_taxon_ids_Organism_id" ON "Organism_taxon_ids" ("Organism_id");

CREATE TABLE "Organism_strains" (
	"Organism_id" INTEGER,
	strains TEXT,
	PRIMARY KEY ("Organism_id", strains),
	FOREIGN KEY("Organism_id") REFERENCES "Organism" (id)
);
CREATE INDEX "ix_Organism_strains_Organism_id" ON "Organism_strains" ("Organism_id");
CREATE INDEX "ix_Organism_strains_strains" ON "Organism_strains" (strains);

CREATE TABLE "Individual" (
	id INTEGER NOT NULL,
	name TEXT,
	email TEXT,
	"primaryContact" BOOLEAN,
	affiliation TEXT,
	orcid TEXT,
	"Dataset_uid" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Individual_id" ON "Individual" (id);

CREATE TABLE "OntologyAnnotation" (
	term_id TEXT NOT NULL,
	preferred_name TEXT NOT NULL,
	canonical_name TEXT NOT NULL,
	"Dataset_uid" INTEGER,
	PRIMARY KEY (term_id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_OntologyAnnotation_term_id" ON "OntologyAnnotation" (term_id);

CREATE TABLE "Contributor" (
	id INTEGER NOT NULL,
	"contributorType" VARCHAR(21),
	name TEXT,
	email TEXT,
	"primaryContact" BOOLEAN,
	affiliation TEXT,
	orcid TEXT,
	"Dataset_uid" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Contributor_id" ON "Contributor" (id);

CREATE TABLE "MediaSet" (
	id INTEGER NOT NULL,
	media_id INTEGER,
	revision INTEGER,
	osti_id INTEGER,
	document_page_count INTEGER,
	mime_type TEXT,
	media_title TEXT,
	media_source TEXT,
	date_added DATETIME,
	date_updated DATETIME,
	date_valid_end DATETIME,
	"Dataset_uid" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_MediaSet_id" ON "MediaSet" (id);

CREATE TABLE "Geolocation" (
	id INTEGER NOT NULL,
	geolocation_type VARCHAR(7),
	label TEXT,
	horizontal_accuracy FLOAT,
	vertical_accuracy FLOAT,
	"Dataset_uid" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Geolocation_id" ON "Geolocation" (id);

CREATE TABLE "Dataset_additional_brcs" (
	"Dataset_uid" INTEGER,
	additional_brcs VARCHAR(5),
	PRIMARY KEY ("Dataset_uid", additional_brcs),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_additional_brcs_Dataset_uid" ON "Dataset_additional_brcs" ("Dataset_uid");
CREATE INDEX "ix_Dataset_additional_brcs_additional_brcs" ON "Dataset_additional_brcs" (additional_brcs);

CREATE TABLE "Dataset_has_related_ids" (
	"Dataset_uid" INTEGER,
	has_related_ids TEXT,
	PRIMARY KEY ("Dataset_uid", has_related_ids),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_has_related_ids_has_related_ids" ON "Dataset_has_related_ids" (has_related_ids);
CREATE INDEX "ix_Dataset_has_related_ids_Dataset_uid" ON "Dataset_has_related_ids" ("Dataset_uid");

CREATE TABLE "Dataset_species" (
	"Dataset_uid" INTEGER,
	species_id INTEGER,
	PRIMARY KEY ("Dataset_uid", species_id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid),
	FOREIGN KEY(species_id) REFERENCES "Organism" (id)
);
CREATE INDEX "ix_Dataset_species_species_id" ON "Dataset_species" (species_id);
CREATE INDEX "ix_Dataset_species_Dataset_uid" ON "Dataset_species" ("Dataset_uid");

CREATE TABLE "Dataset_plasmid_features" (
	"Dataset_uid" INTEGER,
	plasmid_features_uid INTEGER,
	PRIMARY KEY ("Dataset_uid", plasmid_features_uid),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid),
	FOREIGN KEY(plasmid_features_uid) REFERENCES "Plasmid" (uid)
);
CREATE INDEX "ix_Dataset_plasmid_features_Dataset_uid" ON "Dataset_plasmid_features" ("Dataset_uid");
CREATE INDEX "ix_Dataset_plasmid_features_plasmid_features_uid" ON "Dataset_plasmid_features" (plasmid_features_uid);

CREATE TABLE "Dataset_topic" (
	"Dataset_uid" INTEGER,
	topic VARCHAR(38) NOT NULL,
	PRIMARY KEY ("Dataset_uid", topic),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_topic_topic" ON "Dataset_topic" (topic);
CREATE INDEX "ix_Dataset_topic_Dataset_uid" ON "Dataset_topic" ("Dataset_uid");

CREATE TABLE "Dataset_theme" (
	"Dataset_uid" INTEGER,
	theme VARCHAR(29),
	PRIMARY KEY ("Dataset_uid", theme),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_theme_theme" ON "Dataset_theme" (theme);
CREATE INDEX "ix_Dataset_theme_Dataset_uid" ON "Dataset_theme" ("Dataset_uid");

CREATE TABLE "Dataset_category" (
	"Dataset_uid" INTEGER,
	category TEXT,
	PRIMARY KEY ("Dataset_uid", category),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_category_Dataset_uid" ON "Dataset_category" ("Dataset_uid");
CREATE INDEX "ix_Dataset_category_category" ON "Dataset_category" (category);

CREATE TABLE "Dataset_relatedItem" (
	"Dataset_uid" INTEGER,
	"relatedItem_id" INTEGER,
	PRIMARY KEY ("Dataset_uid", "relatedItem_id"),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid),
	FOREIGN KEY("relatedItem_id") REFERENCES "RelatedItem" (id)
);
CREATE INDEX "ix_Dataset_relatedItem_relatedItem_id" ON "Dataset_relatedItem" ("relatedItem_id");
CREATE INDEX "ix_Dataset_relatedItem_Dataset_uid" ON "Dataset_relatedItem" ("Dataset_uid");

CREATE TABLE "Dataset_keywords" (
	"Dataset_uid" INTEGER,
	keywords TEXT,
	PRIMARY KEY ("Dataset_uid", keywords),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_keywords_Dataset_uid" ON "Dataset_keywords" ("Dataset_uid");
CREATE INDEX "ix_Dataset_keywords_keywords" ON "Dataset_keywords" (keywords);

CREATE TABLE "Dataset_languages" (
	"Dataset_uid" INTEGER,
	languages TEXT,
	PRIMARY KEY ("Dataset_uid", languages),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_languages_Dataset_uid" ON "Dataset_languages" ("Dataset_uid");
CREATE INDEX "ix_Dataset_languages_languages" ON "Dataset_languages" (languages);

CREATE TABLE "Dataset_programming_languages" (
	"Dataset_uid" INTEGER,
	programming_languages TEXT,
	PRIMARY KEY ("Dataset_uid", programming_languages),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_programming_languages_Dataset_uid" ON "Dataset_programming_languages" ("Dataset_uid");
CREATE INDEX "ix_Dataset_programming_languages_programming_languages" ON "Dataset_programming_languages" (programming_languages);

CREATE TABLE "Dataset_licenses" (
	"Dataset_uid" INTEGER,
	licenses TEXT,
	PRIMARY KEY ("Dataset_uid", licenses),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid)
);
CREATE INDEX "ix_Dataset_licenses_licenses" ON "Dataset_licenses" (licenses);
CREATE INDEX "ix_Dataset_licenses_Dataset_uid" ON "Dataset_licenses" ("Dataset_uid");

CREATE TABLE "Plasmid_promoters" (
	"Plasmid_uid" INTEGER,
	promoters TEXT,
	PRIMARY KEY ("Plasmid_uid", promoters),
	FOREIGN KEY("Plasmid_uid") REFERENCES "Plasmid" (uid)
);
CREATE INDEX "ix_Plasmid_promoters_promoters" ON "Plasmid_promoters" (promoters);
CREATE INDEX "ix_Plasmid_promoters_Plasmid_uid" ON "Plasmid_promoters" ("Plasmid_uid");

CREATE TABLE "Plasmid_replicates_in" (
	"Plasmid_uid" INTEGER,
	replicates_in_id INTEGER,
	PRIMARY KEY ("Plasmid_uid", replicates_in_id),
	FOREIGN KEY("Plasmid_uid") REFERENCES "Plasmid" (uid),
	FOREIGN KEY(replicates_in_id) REFERENCES "Organism" (id)
);
CREATE INDEX "ix_Plasmid_replicates_in_Plasmid_uid" ON "Plasmid_replicates_in" ("Plasmid_uid");
CREATE INDEX "ix_Plasmid_replicates_in_replicates_in_id" ON "Plasmid_replicates_in" (replicates_in_id);

CREATE TABLE "Plasmid_selection_markers" (
	"Plasmid_uid" INTEGER,
	selection_markers TEXT,
	PRIMARY KEY ("Plasmid_uid", selection_markers),
	FOREIGN KEY("Plasmid_uid") REFERENCES "Plasmid" (uid)
);
CREATE INDEX "ix_Plasmid_selection_markers_selection_markers" ON "Plasmid_selection_markers" (selection_markers);
CREATE INDEX "ix_Plasmid_selection_markers_Plasmid_uid" ON "Plasmid_selection_markers" ("Plasmid_uid");

CREATE TABLE "BRCOrganization" (
	id INTEGER NOT NULL,
	"organizationName" TEXT,
	wikidata_id TEXT,
	ror_id TEXT,
	"Dataset_uid" INTEGER,
	"Individual_id" INTEGER,
	"Contributor_id" INTEGER,
	"parentOrganization_id" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid),
	FOREIGN KEY("Individual_id") REFERENCES "Individual" (id),
	FOREIGN KEY("Contributor_id") REFERENCES "Contributor" (id),
	FOREIGN KEY("parentOrganization_id") REFERENCES "BRCOrganization" (id)
);
CREATE INDEX "ix_BRCOrganization_id" ON "BRCOrganization" (id);

CREATE TABLE "MediaFile" (
	id INTEGER NOT NULL,
	media_file_id INTEGER,
	media_id INTEGER,
	checksum TEXT,
	revision INTEGER,
	parent_media_file_id INTEGER,
	media_type TEXT,
	url TEXT,
	mime_type TEXT,
	media_source TEXT,
	file_size_bytes INTEGER,
	duration_seconds INTEGER,
	document_page_count INTEGER,
	subtitle_tracks INTEGER,
	video_tracks INTEGER,
	pdf_version TEXT,
	pdfa_conformance TEXT,
	pdfa_part TEXT,
	pdfua_part TEXT,
	date_file_added DATETIME,
	date_file_updated DATETIME,
	"MediaSet_id" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("MediaSet_id") REFERENCES "MediaSet" (id)
);
CREATE INDEX "ix_MediaFile_id" ON "MediaFile" (id);

CREATE TABLE "GeoPoint" (
	id INTEGER NOT NULL,
	latitude FLOAT NOT NULL,
	longitude FLOAT NOT NULL,
	altitude FLOAT,
	"Geolocation_id" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("Geolocation_id") REFERENCES "Geolocation" (id)
);
CREATE INDEX "ix_GeoPoint_id" ON "GeoPoint" (id);

CREATE TABLE "Individual_individual_roles" (
	"Individual_id" INTEGER,
	individual_roles VARCHAR(19),
	PRIMARY KEY ("Individual_id", individual_roles),
	FOREIGN KEY("Individual_id") REFERENCES "Individual" (id)
);
CREATE INDEX "ix_Individual_individual_roles_Individual_id" ON "Individual_individual_roles" ("Individual_id");
CREATE INDEX "ix_Individual_individual_roles_individual_roles" ON "Individual_individual_roles" (individual_roles);

CREATE TABLE "Contributor_individual_roles" (
	"Contributor_id" INTEGER,
	individual_roles VARCHAR(19),
	PRIMARY KEY ("Contributor_id", individual_roles),
	FOREIGN KEY("Contributor_id") REFERENCES "Contributor" (id)
);
CREATE INDEX "ix_Contributor_individual_roles_Contributor_id" ON "Contributor_individual_roles" ("Contributor_id");
CREATE INDEX "ix_Contributor_individual_roles_individual_roles" ON "Contributor_individual_roles" (individual_roles);

CREATE TABLE "MediaSet_access_limitations" (
	"MediaSet_id" INTEGER,
	access_limitations TEXT,
	PRIMARY KEY ("MediaSet_id", access_limitations),
	FOREIGN KEY("MediaSet_id") REFERENCES "MediaSet" (id)
);
CREATE INDEX "ix_MediaSet_access_limitations_access_limitations" ON "MediaSet_access_limitations" (access_limitations);
CREATE INDEX "ix_MediaSet_access_limitations_MediaSet_id" ON "MediaSet_access_limitations" ("MediaSet_id");

CREATE TABLE "Funding" (
	id INTEGER NOT NULL,
	"awardNumber" TEXT,
	"awardTitle" TEXT,
	"awardURI" TEXT,
	"fundingOrganization_id" INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY("fundingOrganization_id") REFERENCES "BRCOrganization" (id)
);
CREATE INDEX "ix_Funding_id" ON "Funding" (id);

CREATE TABLE "Dataset_funding" (
	"Dataset_uid" INTEGER,
	funding_id INTEGER,
	PRIMARY KEY ("Dataset_uid", funding_id),
	FOREIGN KEY("Dataset_uid") REFERENCES "Dataset" (uid),
	FOREIGN KEY(funding_id) REFERENCES "Funding" (id)
);
CREATE INDEX "ix_Dataset_funding_funding_id" ON "Dataset_funding" (funding_id);
CREATE INDEX "ix_Dataset_funding_Dataset_uid" ON "Dataset_funding" ("Dataset_uid");
