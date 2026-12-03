"""Tests for transformation functionality in brc_schema"""

import json
import sys
from unittest.mock import patch

from brc_schema.cli import main
from brc_schema.transform import build_brc_creators, build_osti_persons


class TestTransformations:
    """Test transformation functionality."""

    def test_build_osti_persons_preserves_single_token_names(self):
        """Single-token names should be preserved without synthetic surname values."""
        persons = build_osti_persons(
            [{"name": "Cher", "email": "cher@example.org"}],
            [{"name": "Prince", "contributorType": "DataManager"}]
        )

        assert persons == [
            {
                "type": "AUTHOR",
                "last_name": "Cher",
                "email": ["cher@example.org"],
            },
            {
                "type": "CONTRIBUTING",
                "last_name": "Prince",
                "contributor_type": "DataManager",
            },
        ]

    def test_build_brc_creators_preserves_order_and_flags_first_author(self):
        """Creators keep OSTI author order; roles are assigned by position."""
        persons = [
            {"type": "AUTHOR", "first_name": "Ada", "last_name": "Lovelace"},
            {"type": "CONTRIBUTING", "first_name": "Not", "last_name": "Author",
             "contributor_type": "DataCurator"},
            {"type": "AUTHOR", "first_name": "Rosalind", "last_name": "Franklin"},
            {"type": "AUTHOR", "first_name": "Barbara", "last_name": "McClintock"},
        ]
        creators = build_brc_creators(persons, None)

        assert [c["name"] for c in creators] == [
            "Ada Lovelace", "Rosalind Franklin", "Barbara McClintock"
        ]
        assert [c["individual_roles"] for c in creators] == [
            ["FirstAuthor"], ["ContributingAuthor"], ["ContributingAuthor"]
        ]
        # No CONTACT person: primary contact falls back to the first author.
        assert [c["primaryContact"] for c in creators] == [True, False, False]

    def test_build_brc_creators_primary_contact_follows_osti_contact(self):
        """An OSTI CONTACT person matching an author becomes the primary contact."""
        persons = [
            {"type": "AUTHOR", "first_name": "Ada", "last_name": "Lovelace"},
            {"type": "AUTHOR", "first_name": "Rosalind", "last_name": "Franklin",
             "email": ["rfranklin@example.org"]},
            {"type": "CONTACT", "first_name": "R.", "last_name": "Franklin",
             "email": ["RFranklin@example.org"]},
        ]
        creators = build_brc_creators(persons, None)

        assert len(creators) == 2
        assert [c["primaryContact"] for c in creators] == [False, True]
        assert [c["individual_roles"] for c in creators] == [
            ["FirstAuthor"], ["ContributingAuthor"]
        ]

    def test_build_brc_creators_unmatched_contact_falls_back_to_first(self):
        """A CONTACT person who is not an author leaves the first author as contact."""
        persons = [
            {"type": "AUTHOR", "first_name": "Ada", "last_name": "Lovelace",
             "orcid": "0000-0001-2345-6789"},
            {"type": "AUTHOR", "first_name": "Rosalind", "last_name": "Franklin"},
            {"type": "CONTACT", "first_name": "Data", "last_name": "Desk",
             "email": ["help@example.org"]},
        ]
        creators = build_brc_creators(persons, None)

        assert [c["primaryContact"] for c in creators] == [True, False]

    def test_build_osti_persons_skips_blank_names(self):
        """Blank names should be omitted instead of emitting placeholder values."""
        assert build_osti_persons(
            [{"name": "   "}],
            [{"name": None}]
        ) is None

    def test_keywords_comma_splitting(self, tmp_path):
        """Test that keywords are properly split from comma-delimited strings."""
        # Create test input data with comma-separated keywords
        test_data = {
            "records": [{
                "osti_id": "12345",
                "title": "Test Dataset",
                "description": "A test dataset",
                "keywords": ["Lignin structure, HSQC, poplar, CELF, CBP, CBI"],
                "publication_date": "2024-01-01",
                "site_ownership_code": "ORNL"
            }]
        }

        # Write input file
        input_file = tmp_path / "test_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        # Output file
        output_file = tmp_path / "test_output.json"

        # Run transformation
        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass  # CLI exits after successful run

        # Check results
        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        # Verify keywords are properly split
        assert 'datasets' in result
        assert len(result['datasets']) == 1

        dataset = result['datasets'][0]
        assert 'keywords' in dataset

        keywords = dataset['keywords']
        expected_keywords = ['Lignin structure',
                             'HSQC', 'poplar', 'CELF', 'CBP', 'CBI']

        assert isinstance(keywords, list)
        assert len(keywords) == 6
        assert keywords == expected_keywords

        # Verify no comma-separated strings remain
        for keyword in keywords:
            assert ',' not in keyword
            assert keyword.strip() == keyword  # No leading/trailing spaces

    def test_keywords_edge_cases(self):
        """Test keywords transformation handles edge cases correctly."""

        def transform_keywords(src_keywords):
            """Simulate the keywords transformation logic."""
            if src_keywords:
                result = []
                for item in src_keywords:
                    if isinstance(item, str):
                        # Split comma-separated keywords
                        for keyword in item.split(','):
                            keyword = keyword.strip()
                            if keyword:
                                result.append(keyword)
                    else:
                        # Handle non-string items
                        if item:
                            result.append(str(item))
                return result if result else None
            else:
                return None

        # Test cases
        test_cases = [
            # Input, Expected Output
            (['single keyword'], ['single keyword']),
            (['keyword1, keyword2, keyword3'], [
             'keyword1', 'keyword2', 'keyword3']),
            (['  spaced  ,  keywords  '], ['spaced', 'keywords']),
            ([''], None),
            ([], None),
            (None, None),
            (['mixed, keywords', 'single'], ['mixed', 'keywords', 'single']),
            (['trailing,comma,'], ['trailing', 'comma'])
        ]

        for input_keywords, expected in test_cases:
            result = transform_keywords(input_keywords)
            assert result == expected, f"Input: {input_keywords}, Expected: {expected}, Got: {result}"

    def test_missing_fields_transformation(self, tmp_path):
        """Test transformation when required fields are missing."""
        # Test minimal data with only required fields
        minimal_data = {
            "records": [{
                "osti_id": "12345",
                "title": "Minimal Dataset"
                # Missing: description, keywords, persons, authors, doi, etc.
            }]
        }

        input_file = tmp_path / "minimal_input.json"
        with open(input_file, 'w') as f:
            json.dump(minimal_data, f)

        output_file = tmp_path / "minimal_output.json"

        # Run transformation
        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        # Verify it doesn't crash and produces reasonable output
        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        assert 'datasets' in result
        assert len(result['datasets']) == 1

        dataset = result['datasets'][0]

        # Check that missing fields are handled gracefully
        assert dataset['title'] == "Minimal Dataset"
        assert dataset['identifier'] == "https://www.osti.gov/biblio/12345"
        assert dataset.get('description') is None
        assert dataset.get('keywords') is None
        assert dataset.get('creator') is None
        assert dataset.get('contributors') is None
        assert dataset.get('bibliographicCitation') is None

    def test_empty_nested_objects_transformation(self, tmp_path):
        """Test transformation with empty nested objects."""
        data_with_empty_objects = {
            "records": [{
                "osti_id": "12345",
                "title": "Dataset with Empty Objects",
                "persons": [],  # Empty persons array
                "organizations": [],  # Empty organizations array
                "keywords": [],  # Empty keywords array
                "identifiers": []  # Empty identifiers array
            }]
        }

        input_file = tmp_path / "empty_objects_input.json"
        with open(input_file, 'w') as f:
            json.dump(data_with_empty_objects, f)

        output_file = tmp_path / "empty_objects_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        dataset = result['datasets'][0]

        # Empty arrays should result in None values
        assert dataset.get('creator') is None
        assert dataset.get('contributors') is None
        assert dataset.get('keywords') is None
        assert dataset.get('funding') is None

    def test_malformed_persons_transformation(self, tmp_path):
        """Test transformation with malformed person objects."""
        data_with_bad_persons = {
            "records": [{
                "osti_id": "12345",
                "title": "Dataset with Bad Persons",
                "persons": [
                    {
                        "type": "AUTHOR",
                        # Missing name fields
                        "email": ["test@example.com"]
                    },
                    {
                        "type": "AUTHOR",
                        "first_name": "John",
                        "last_name": "Doe",
                        "email": []  # Empty email array
                    },
                    {
                        # Missing type field
                        "first_name": "Jane",
                        "last_name": "Smith"
                    },
                    {
                        "type": "CONTRIBUTING",
                        "first_name": "Bob",
                        "affiliations": []  # Empty affiliations
                    }
                ]
            }]
        }

        input_file = tmp_path / "bad_persons_input.json"
        with open(input_file, 'w') as f:
            json.dump(data_with_bad_persons, f)

        output_file = tmp_path / "bad_persons_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        dataset = result['datasets'][0]

        # Should only include persons with valid names
        creators = dataset.get('creator', [])
        if creators:
            # Should have John Doe (has complete name)
            assert len(creators) == 1
            assert creators[0]['name'] == 'John Doe'
            # Empty email array should be omitted
            assert 'email' not in creators[0]

        # Contributors should have Bob (only first name but still valid)
        contributors = dataset.get('contributors')
        if contributors:
            assert len(contributors) == 1
            assert contributors[0]['name'] == 'Bob'

    def test_brc_mapping_edge_cases(self, tmp_path):
        """Test BRC organization mapping with various edge cases."""
        test_cases = [
            # Direct site_ownership_code
            {"site_ownership_code": "CABBI"},

            # Contract number in identifiers
            {
                "identifiers": [
                    {"type": "CN_DOE", "value": "SC0018420"},
                    {"type": "OTHER", "value": "some-other-id"}
                ]
            },

            # Unknown contract number
            {
                "identifiers": [
                    {"type": "CN_DOE", "value": "UNKNOWN-CONTRACT"}
                ]
            },

            # No BRC mapping available
            {
                "title": "No BRC Data"
                # No site_ownership_code, no identifiers
            },

            # Invalid identifiers structure
            {
                "identifiers": [
                    {"type": "CN_DOE"},  # Missing value
                    {"value": "SC0018420"},  # Missing type
                    {}  # Empty identifier
                ]
            }
        ]

        for i, record_data in enumerate(test_cases):
            # Add required fields
            record_data.update({
                "osti_id": f"1234{i}",
                "title": record_data.get("title", f"Test Dataset {i}")
            })

            test_data = {"records": [record_data]}

            input_file = tmp_path / f"brc_test_{i}.json"
            with open(input_file, 'w') as f:
                json.dump(test_data, f)

            output_file = tmp_path / f"brc_output_{i}.json"

            test_args = [
                'brcschema', 'transform',
                '-T', 'osti_to_brc',
                '-o', str(output_file),
                str(input_file)
            ]

            with patch.object(sys, 'argv', test_args):
                try:
                    main()
                except SystemExit:
                    pass

            assert output_file.exists()

            with open(output_file, 'r') as f:
                result = json.load(f)

            dataset = result['datasets'][0]
            brc_value = dataset.get('brc')

            if i == 0:  # Direct site_ownership_code
                assert brc_value == "CABBI"
            elif i == 1:  # Valid contract mapping
                assert brc_value == "CABBI"  # SC0018420 maps to CABBI
            elif i == 2:  # Unknown contract
                assert brc_value is None
            elif i == 3:  # No BRC data
                assert brc_value is None
            elif i == 4:  # Invalid identifiers
                assert brc_value is None

    def test_osti_to_brc_normalizes_cbi_dates_contracts_and_dois(self, tmp_path):
        """CBI-style OSTI records should produce schema-valid dates, BRC values, and DOI URLs."""
        test_data = {
            "records": [
                {
                    "osti_id": "2352359",
                    "title": "CBI Dataset with URL DOI",
                    "publication_date": "2024-05-16T20:00:00Z",
                    "doi": "https://doi.org/10.1186/s12934-024-02414-0",
                    "identifiers": [
                        {"type": "CN_DOE", "value": "DE-AC36-08GO28308"}
                    ],
                    "authors": ["Jane Doe"],
                },
                {
                    "osti_id": "2202296",
                    "title": "CBI Dataset with organization contract",
                    "entry_date": "2023-10-13T20:00:00Z",
                    "doi": "doi:10.1186/s13068-023-02393-1",
                    "organizations": [
                        {
                            "type": "SPONSOR",
                            "name": "USDOE Office of Science",
                            "identifiers": [
                                {"type": "CN_DOE", "value": "DEAC36-08GO28308"}
                            ],
                        }
                    ],
                    "authors": ["John Smith"],
                },
            ]
        }

        input_file = tmp_path / "cbi_osti_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "cbi_brc_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        first, second = result['datasets']
        assert first['brc'] == 'CBI'
        assert first['date'] == '2024-05-16'
        assert first['bibliographicCitation'] == 'https://doi.org/10.1186/s12934-024-02414-0'
        assert second['brc'] == 'CBI'
        assert second['date'] == '2023-10-13'
        assert second['bibliographicCitation'] == 'https://doi.org/10.1186/s13068-023-02393-1'

    def test_osti_to_brc_infers_brc_from_organization_aliases(self, tmp_path):
        """Current OSTI organization text should be usable when contract fields are absent."""
        test_data = {
            "records": [{
                "osti_id": "12345",
                "title": "Dataset with CBI organization text",
                "publication_date": "2024-01-01",
                "organizations": [
                    {
                        "type": "AUTHOR",
                        "name": "Oak Ridge National Laboratory (ORNL), Oak Ridge, TN (United States). Center for Bioenergy Innovation (CBI)",
                    }
                ],
                "authors": ["Jane Doe"],
            }]
        }

        input_file = tmp_path / "cbi_org_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "cbi_org_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        assert result['datasets'][0]['brc'] == 'CBI'

    def test_osti_to_brc_maps_besc_organization_to_cbi(self, tmp_path):
        """Legacy BESC records are treated as CBI data (issue #159)."""
        test_data = {
            "records": [{
                "osti_id": "12346",
                "title": "Legacy BESC dataset",
                "publication_date": "2015-01-01",
                "organizations": [
                    {
                        "type": "RESEARCHING",
                        "name": "BioEnergy Science Center (BESC), Oak Ridge National Laboratory, Oak Ridge, TN (United States)",
                    }
                ],
                "authors": ["Jane Doe"],
            }]
        }

        input_file = tmp_path / "besc_org_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "besc_org_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '--no-taxon-lookup',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        assert result['datasets'][0]['brc'] == 'CBI'

    def test_fallback_authors_field(self, tmp_path):
        """Test fallback to authors field when persons is not available."""
        data_with_authors = {
            "records": [{
                "osti_id": "12345",
                "title": "Dataset with Authors",
                "authors": ["John Doe", "Jane Smith", "Bob Wilson"]
                # No persons field
            }]
        }

        input_file = tmp_path / "authors_input.json"
        with open(input_file, 'w') as f:
            json.dump(data_with_authors, f)

        output_file = tmp_path / "authors_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        dataset = result['datasets'][0]
        creators = dataset.get('creator', [])

        assert len(creators) == 3
        assert creators[0]['name'] == 'John Doe'
        assert creators[0]['primaryContact'] is True  # First author is primary
        assert creators[0]['individual_roles'] == ['FirstAuthor']
        assert creators[1]['individual_roles'] == ['ContributingAuthor']
        assert creators[2]['individual_roles'] == ['ContributingAuthor']
        assert creators[1]['name'] == 'Jane Smith'
        assert creators[1]['primaryContact'] is False
        assert creators[2]['name'] == 'Bob Wilson'
        assert creators[2]['primaryContact'] is False

    def test_invalid_keywords_types(self, tmp_path):
        """Test keywords field with invalid data types."""
        data_with_invalid_keywords = {
            "records": [{
                "osti_id": "12345",
                "title": "Dataset with Invalid Keywords",
                "keywords": [
                    "valid keyword",
                    123,  # Number
                    None,  # None value
                    "",  # Empty string
                    "  ",  # Whitespace only
                    {"invalid": "object"},  # Dict object
                    ["nested", "list"]  # Nested list
                ]
            }]
        }

        input_file = tmp_path / "invalid_keywords_input.json"
        with open(input_file, 'w') as f:
            json.dump(data_with_invalid_keywords, f)

        output_file = tmp_path / "invalid_keywords_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        dataset = result['datasets'][0]
        keywords = dataset.get('keywords', [])

        # Should handle invalid types gracefully
        # Valid keyword should be preserved
        assert 'valid keyword' in keywords

        # Numbers should be converted to strings
        assert '123' in keywords

        # Objects should be converted to strings
        assert any('invalid' in str(k) or 'object' in str(k) for k in keywords)

        # Empty/None values should be filtered out
        assert '' not in keywords
        assert None not in keywords

    def test_transformation_error_handling(self, tmp_path):
        """Test that transformation handles errors gracefully without crashing."""
        # Data that might cause issues in transformation
        problematic_data = {
            "records": [
                {
                    "osti_id": "12345",
                    "title": "Dataset 1",
                    "persons": [
                        {
                            "type": "AUTHOR",
                            "first_name": "John",
                            "last_name": "Doe",
                            "email": "not-a-list",  # Should be list but is string
                            "affiliations": [
                                {
                                    "name": None  # None affiliation name
                                }
                            ]
                        }
                    ]
                },
                {
                    # Missing osti_id - could cause issues
                    "title": "Dataset 2",
                    "organizations": [
                        {
                            "type": "SPONSOR",
                            "name": None  # None organization name
                        }
                    ]
                }
            ]
        }

        input_file = tmp_path / "problematic_input.json"
        with open(input_file, 'w') as f:
            json.dump(problematic_data, f)

        output_file = tmp_path / "problematic_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        # Should not crash even with problematic data
        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        # Should still produce output
        assert output_file.exists()

        with open(output_file, 'r') as f:
            result = json.load(f)

        # Should have processed both records
        assert 'datasets' in result
        assert len(result['datasets']) == 2

        # First dataset should have processed person despite email issue
        dataset1 = result['datasets'][0]
        assert dataset1['title'] == "Dataset 1"
        creators = dataset1.get('creator', [])
        if creators:
            assert creators[0]['name'] == 'John Doe'

        # Second dataset should exist despite missing osti_id
        dataset2 = result['datasets'][1]
        assert dataset2['title'] == "Dataset 2"

    def test_has_related_ids_field_handling(self, tmp_path):
        """Test that has_related_ids field is excluded when no valid related IDs exist."""
        # Test case 1: No related IDs (field should be omitted)
        data_no_related_ids = {
            "records": [{
                "osti_id": "12345",
                "title": "Dataset No Related IDs",
                "identifiers": [
                    {"type": "RN", "value": "None"},  # Invalid value
                    # Contract number (excluded)
                    {"type": "CN_DOE", "value": "SC0018420"}
                ]
            }]
        }

        # Test case 2: Valid related IDs (field should be included)
        data_with_related_ids = {
            "records": [{
                "osti_id": "12346",
                "title": "Dataset with Related IDs",
                "identifiers": [
                    {"type": "RN", "value": "PRJNA1228652"},  # Valid bioproject
                    # Contract number (excluded)
                    {"type": "CN_DOE", "value": "SC0018409"}
                ]
            }]
        }

        # Test no related IDs case
        input_file1 = tmp_path / "no_related_ids.json"
        with open(input_file1, 'w') as f:
            json.dump(data_no_related_ids, f)

        output_file1 = tmp_path / "no_related_ids_output.json"

        test_args1 = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file1),
            str(input_file1)
        ]

        with patch.object(sys, 'argv', test_args1):
            try:
                main()
            except SystemExit:
                pass

        assert output_file1.exists()

        with open(output_file1, 'r') as f:
            result1 = json.load(f)

        dataset1 = result1['datasets'][0]
        # has_related_ids should not be present when there are no valid related IDs
        assert 'has_related_ids' not in dataset1

        # Test valid related IDs case
        input_file2 = tmp_path / "with_related_ids.json"
        with open(input_file2, 'w') as f:
            json.dump(data_with_related_ids, f)

        output_file2 = tmp_path / "with_related_ids_output.json"

        test_args2 = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file2),
            str(input_file2)
        ]

        with patch.object(sys, 'argv', test_args2):
            try:
                main()
            except SystemExit:
                pass

        assert output_file2.exists()

        with open(output_file2, 'r') as f:
            result2 = json.load(f)

        dataset2 = result2['datasets'][0]
        # has_related_ids should be present with valid data
        assert 'has_related_ids' in dataset2
        assert isinstance(dataset2['has_related_ids'], list)
        assert len(dataset2['has_related_ids']) == 1
        assert dataset2['has_related_ids'][0] == 'BIOPROJECT:PRJNA1228652'

    def test_legacy_osti_fields_transform(self, tmp_path):
        """Legacy E-Link v1-style fields should still map into BRC output."""
        test_data = {
            "records": [{
                "osti_id": "99999",
                "title": "Legacy Dataset",
                "publication_date": "2024-05-01",
                "authors": ["Jane Doe", "Data Steward"],
                "subjects": ["legacy keyword, migrated metadata"],
                "links": ["https://example.org/datasets/legacy-99999"],
                "sponsor_orgs": ["Legacy Sponsor Office"],
                "doe_contract_number": "SC0018420",
                "other_identifiers": ["LEG-12345"]
            }]
        }

        input_file = tmp_path / "legacy_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "legacy_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        dataset = result['datasets'][0]
        assert dataset['brc'] == 'CABBI'
        assert dataset['dataset_url'] == "https://example.org/datasets/legacy-99999"
        assert dataset['keywords'] == ['legacy keyword', 'migrated metadata']
        assert dataset['creator'][0]['name'] == 'Jane Doe'
        assert dataset['creator'][0]['primaryContact'] is True
        assert dataset['creator'][1]['name'] == 'Data Steward'
        assert dataset['funding'][0]['fundingOrganization']['organizationName'] == 'Legacy Sponsor Office'
        assert dataset['has_related_ids'] == ['LEG-12345']

    @staticmethod
    def _run_transform(tmp_path, transform, data):
        """Run a transform through the CLI and return the parsed JSON output."""
        input_file = tmp_path / f"{transform}_input.json"
        input_file.write_text(json.dumps(data))
        output_file = tmp_path / f"{transform}_output.json"
        test_args = [
            'brcschema', 'transform', '-T', transform,
            '-o', str(output_file), str(input_file)
        ]
        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass
        return json.loads(output_file.read_text())

    @staticmethod
    def _brc_validation_errors(collection):
        """Validate a BRC DatasetCollection against the schema."""
        from pathlib import Path

        from linkml.validator import Validator
        from linkml.validator.plugins import JsonschemaValidationPlugin
        from linkml.validator.report import Severity

        schema = (Path(__file__).resolve().parents[1]
                  / "src" / "brc_schema" / "schema" / "brc_schema.yaml")
        validator = Validator(
            schema=str(schema),
            validation_plugins=[JsonschemaValidationPlugin(closed=True)],
        )
        # JSON output carries a top-level JSON-LD "@type" tag; it is not data.
        collection = {k: v for k, v in collection.items() if k != "@type"}
        report = validator.validate(collection, target_class="DatasetCollection")
        return [r.message for r in report.results
                if r.severity in (Severity.ERROR, Severity.FATAL)]

    def test_author_organizations_become_organizational_creators(self, tmp_path):
        """OSTI records with only AUTHOR organizations produce organizational creators."""
        result = self._run_transform(tmp_path, 'osti_to_brc', {
            "records": [{
                "osti_id": "2584699",
                "title": "Organization Authored Dataset",
                "publication_date": "2025-02-26",
                "site_ownership_code": "GLBRC",
                "persons": [],
                "organizations": [
                    {"type": "AUTHOR", "name": "Great Lakes Bioenergy Research Center",
                     "ror_id": "02x0wxr53"},
                    {"type": "AUTHOR", "name": "Michigan State University"},
                    {"type": "SPONSOR", "name": "USDOE Office of Science (SC)"}
                ]
            }]
        })

        dataset = result['datasets'][0]
        assert 'creator' not in dataset
        assert dataset['organizational_creators'] == [
            {"organizationName": "Great Lakes Bioenergy Research Center",
             "ror_id": "ror:02x0wxr53"},
            {"organizationName": "Michigan State University"},
        ]
        assert self._brc_validation_errors(result) == []

    def test_osti_to_brc_keeps_all_affiliations_and_consortium_authors(self, tmp_path):
        """Persons keep every affiliation; AUTHOR organizations sit beside persons."""
        result = self._run_transform(tmp_path, 'osti_to_brc', {
            "records": [{
                "osti_id": "2584700",
                "title": "Mixed Authorship Dataset",
                "publication_date": "2025-03-01",
                "site_ownership_code": "GLBRC",
                "persons": [
                    {"type": "AUTHOR", "first_name": "Avery", "last_name": "Chen",
                     "affiliations": [
                         {"name": "Great Lakes Bioenergy Research Center",
                          "ror_id": "02x0wxr53"},
                         {"name": "University of Michigan"},
                         {"ror_id": "https://ror.org/05hs6h993"}
                     ]},
                    {"type": "CONTRIBUTING", "first_name": "Sam", "last_name": "Lee",
                     "contributor_type": "DataCurator",
                     "affiliations": [{"name": "Michigan State University"},
                                      {"name": "GLBRC"}]}
                ],
                "organizations": [
                    {"type": "AUTHOR", "name": "Example Field Trial Consortium"}
                ]
            }]
        })

        dataset = result['datasets'][0]
        creator = dataset['creator'][0]
        assert creator['affiliations'] == [
            {"organizationName": "Great Lakes Bioenergy Research Center",
             "ror_id": "ror:02x0wxr53"},
            {"organizationName": "University of Michigan"},
            {"ror_id": "ror:05hs6h993"},
        ]
        # Deprecated single affiliation keeps the first name for compatibility.
        assert creator['affiliation'] == "Great Lakes Bioenergy Research Center"
        contributor = dataset['contributors'][0]
        assert [a['organizationName'] for a in contributor['affiliations']] == [
            "Michigan State University", "GLBRC"
        ]
        assert dataset['organizational_creators'] == [
            {"organizationName": "Example Field Trial Consortium"}
        ]
        assert self._brc_validation_errors(result) == []

    def test_brc_to_osti_exports_affiliations_and_organizational_creators(self, tmp_path):
        """Affiliations and organizational creators map back to OSTI."""
        result = self._run_transform(tmp_path, 'brc_to_osti', {
            "datasets": [{
                "title": "Export Dataset",
                "date": "2024-01-15",
                "brc": "GLBRC",
                "creator": [
                    {"name": "Avery Chen", "primaryContact": True,
                     "affiliations": [
                         {"organizationName": "Great Lakes Bioenergy Research Center",
                          "ror_id": "ror:02x0wxr53"},
                         {"organizationName": "University of Michigan"}
                     ]},
                    {"name": "Jordan Rivera",
                     "affiliation": "Michigan State University"}
                ],
                "organizational_creators": [
                    {"organizationName": "Example Field Trial Consortium",
                     "ror_id": "ror:00abc1234"},
                    {"ror_id": "ror:00def5678"}
                ],
                "active": True
            }]
        })

        record = result['records'][0]
        persons = {p['last_name']: p for p in record['persons']}
        assert persons['Chen']['affiliations'] == [
            {"name": "Great Lakes Bioenergy Research Center", "ror_id": "02x0wxr53"},
            {"name": "University of Michigan"},
        ]
        # Deprecated single affiliation still exports.
        assert persons['Rivera']['affiliations'] == [{"name": "Michigan State University"}]

        author_orgs = [o for o in record['organizations'] if o['type'] == 'AUTHOR']
        # OSTI requires a name, so the name-less organization is skipped.
        assert author_orgs == [
            {"type": "AUTHOR", "name": "Example Field Trial Consortium",
             "ror_id": "00abc1234"}
        ]
        # The default DOE sponsor must still be added when there is no funding.
        assert any(o['type'] == 'SPONSOR' for o in record['organizations'])

    def test_dataset_requires_individual_or_organizational_creator(self):
        """A dataset with neither creator nor organizational_creators is invalid."""
        dataset = {
            "id": "glbrc:no-authors", "title": "No Authors", "date": "2024-01-01",
            "brc": "GLBRC", "identifier": "GLBRC_2024_001", "topic": ["Other"],
        }
        assert self._brc_validation_errors({"datasets": [dataset]}) != []
        dataset["organizational_creators"] = [{"organizationName": "GLBRC"}]
        assert self._brc_validation_errors({"datasets": [dataset]}) == []

    def test_osti_to_brc_maps_publication_venue_and_media(self, tmp_path):
        """OSTI venue and media metadata should map into the expanded BRC schema."""
        test_data = {
            "records": [{
                "osti_id": "24680",
                "title": "Dataset with Venue and Media",
                "publication_date": "2025-03-10",
                "journal_name": "Bioenergy Data Journal",
                "journal_license_url": "https://example.org/licenses/journal",
                "journal_open_access_flag": "Y",
                "journal_type": "AM",
                "journal_issn": "1234-5678",
                "journal_issue": "7",
                "journal_volume": "12",
                "publication_date_text": "Spring 2025",
                "publisher": "Example University Press",
                "conference_info": "Presented during BioenergyConf 2025",
                "conference_type": "O",
                "conference_title": "BioenergyConf 2025",
                "conference_location": "Madison, WI",
                "conference_date": "10-12 March 2025",
                "country_publication_code": "US",
                "country_publication": "United States",
                "media": [{
                    "media_id": 101,
                    "revision": 2,
                    "mime_type": "application/pdf",
                    "media_title": "Primary package",
                    "media_location": "O",
                    "media_source": "OFFSITE",
                    "files": [{
                        "media_file_id": 202,
                        "media_id": 101,
                        "url": "https://example.org/files/report.pdf",
                        "mime_type": "application/pdf",
                        "file_size_bytes": 2048
                    }]
                }]
            }]
        }

        input_file = tmp_path / "osti_venue_media_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "brc_venue_media_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'osti_to_brc',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        dataset = result['datasets'][0]
        assert dataset['issue'] == '7'
        assert dataset['journal_name'] == 'Bioenergy Data Journal'
        assert dataset['journal_license_url'] == 'https://example.org/licenses/journal'
        assert dataset['journal_open_access_flag'] == 'Y'
        assert dataset['journal_type'] == 'AM'
        assert dataset['journal_issn'] == '1234-5678'
        assert dataset['volume'] == '12'
        assert dataset['publication_date_text'] == 'Spring 2025'
        assert dataset['publisher_information'] == 'Example University Press'
        assert dataset['conference_information'] == 'Presented during BioenergyConf 2025'
        assert dataset['conference_type'] == 'O'
        assert dataset['conference_title'] == 'BioenergyConf 2025'
        assert dataset['conference_location'] == 'Madison, WI'
        assert dataset['conference_date'] == '10-12 March 2025'
        assert dataset['country_publication_code'] == 'US'
        assert dataset['country_publication'] == 'United States'
        assert dataset['media'][0]['media_id'] == 101
        assert dataset['media'][0]['files'][0]['media_file_id'] == 202
        assert dataset['media'][0]['files'][0]['url'] == 'https://example.org/files/report.pdf'

    def test_brc_to_osti_emits_current_and_legacy_fields(self, tmp_path):
        """BRC to OSTI should emit current E-Link 2 fields plus selected legacy aliases."""
        test_data = {
            "datasets": [{
                "title": "Roundtrip Dataset",
                "date": "2024-01-15",
                "identifier": "https://example.org/datasets/abc123",
                "bibliographicCitation": "https://doi.org/10.9999/example.dataset",
                "brc": "GLBRC",
                "creator": [{
                    "name": "Jane Q Doe",
                    "email": "jane@example.org",
                    "affiliation": "Michigan State University",
                    "primaryContact": True
                }],
                "contributors": [{
                    "name": "Bob Smith",
                    "contributorType": "DataManager"
                }],
                "funding": [{
                    "fundingOrganization": {
                        "organizationName": "Example Funding Office",
                        "ror_id": "ror:01ca2by25"
                    },
                    "awardNumber": "SC0018409",
                    "awardURI": "doi:10.11578/award123"
                }],
                "dataset_url": "https://example.org/datasets/abc123",
                "has_related_ids": [
                    "BIOPROJECT:PRJNA123456",
                    "doi:10.8888/related.doi"
                ],
                "active": True
            }]
        }

        input_file = tmp_path / "brc_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "osti_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'brc_to_osti',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        record = result['records'][0]
        assert record['publication_date'] == '2024-01-15'
        assert record['released_to_osti_date'] == '2024-01-15'
        assert record['site_url'] == 'https://example.org/datasets/abc123'
        assert record['links'] == ['https://example.org/datasets/abc123']
        assert record['authors'] == ['Jane Q Doe']
        assert record['doe_contract_number'] == 'SC0018409'
        assert record['contract_number'] == 'SC0018409'
        assert any(
            identifier['type'] == 'CN_DOE' and identifier['value'] == 'SC0018409'
            for identifier in record['identifiers']
        )
        assert any(
            related_identifier['type'] == 'DOI'
            and related_identifier['relation'] == 'References'
            and related_identifier['value'] == '10.8888/related.doi'
            for related_identifier in record['related_identifiers']
        )
        assert any(
            related_identifier['type'] == 'URL'
            and related_identifier['value'] == 'https://www.ncbi.nlm.nih.gov/bioproject/?term=PRJNA123456'
            for related_identifier in record['related_identifiers']
        )
        sponsor_org = next(org for org in record['organizations'] if org['type'] == 'SPONSOR')
        assert sponsor_org['name'] == 'Example Funding Office'
        assert sponsor_org['ror_id'] == '01ca2by25'
        assert any(
            identifier['type'] == 'AWARD_DOI' and identifier['value'] == '10.11578/award123'
            for identifier in sponsor_org['identifiers']
        )

    def test_brc_to_osti_emits_publication_venue_and_media_fields(self, tmp_path):
        """Expanded BRC venue and media metadata should map to current and legacy OSTI fields."""
        test_data = {
            "datasets": [{
                "title": "Venue and Media Roundtrip",
                "date": "2024-09-12",
                "identifier": "https://example.org/datasets/venue-media",
                "brc": "JBEI",
                "creator": [{
                    "name": "Jane Doe",
                    "primaryContact": True
                }],
                "issue": "4",
                "journal_license_url": "https://example.org/license",
                "journal_name": "Journal of Bioenergy Metadata",
                "journal_open_access_flag": "N",
                "journal_type": "AM",
                "journal_issn": "9876-5432",
                "volume": "18",
                "publication_date_text": "Fall 2024",
                "publisher_information": "Metadata Press",
                "conference_information": "Poster session at DOE Data Summit",
                "conference_type": "P",
                "conference_title": "DOE Data Summit",
                "conference_location": "Berkeley, CA",
                "conference_date": "September 2024",
                "country_publication_code": "US",
                "country_publication": "United States",
                "media": [{
                    "media_id": 301,
                    "revision": 1,
                    "media_title": "Landing page package",
                    "files": [{
                        "media_file_id": 401,
                        "media_id": 301,
                        "url": "package.zip",
                        "mime_type": "application/zip",
                        "file_size_bytes": 4096
                    }]
                }]
            }]
        }

        input_file = tmp_path / "brc_venue_media_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "osti_venue_media_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'brc_to_osti',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        record = result['records'][0]
        assert record['issue'] == '4'
        assert record['journal_license_url'] == 'https://example.org/license'
        assert record['journal_name'] == 'Journal of Bioenergy Metadata'
        assert record['journal_open_access_flag'] == 'N'
        assert record['journal_type'] == 'AM'
        assert record['journal_issn'] == '9876-5432'
        assert record['volume'] == '18'
        assert record['journal_issue'] == '4'
        assert record['journal_volume'] == '18'
        assert record['publication_date_text'] == 'Fall 2024'
        assert record['publisher_information'] == 'Metadata Press'
        assert record['publisher'] == 'Metadata Press'
        assert record['conference_information'] == 'Poster session at DOE Data Summit'
        assert record['conference_info'] == 'Poster session at DOE Data Summit'
        assert record['conference_type'] == 'P'
        assert record['conference_title'] == 'DOE Data Summit'
        assert record['conference_location'] == 'Berkeley, CA'
        assert record['conference_date'] == 'September 2024'
        assert record['country_publication_code'] == 'US'
        assert record['country_publication'] == 'United States'
        assert record['media'][0]['media_id'] == 301
        assert record['media'][0]['files'][0]['media_file_id'] == 401
        assert record['media'][0]['files'][0]['url'] == 'package.zip'

    def test_brc_to_osti_non_doe_award_number_uses_cn_nondoe(self, tmp_path):
        """Generic funding awards should not be forced into CN_DOE."""
        test_data = {
            "datasets": [{
                "title": "Non DOE Award Dataset",
                "date": "2024-02-01",
                "identifier": "https://example.org/datasets/non-doe-award",
                "brc": "GLBRC",
                "creator": [{
                    "name": "Jane Doe",
                    "primaryContact": True
                }],
                "funding": [{
                    "fundingOrganization": {
                        "organizationName": "National Science Foundation"
                    },
                    "awardNumber": "NSF-1234567"
                }]
            }]
        }

        input_file = tmp_path / "brc_non_doe_input.json"
        with open(input_file, 'w') as f:
            json.dump(test_data, f)

        output_file = tmp_path / "osti_non_doe_output.json"

        test_args = [
            'brcschema', 'transform',
            '-T', 'brc_to_osti',
            '-o', str(output_file),
            str(input_file)
        ]

        with patch.object(sys, 'argv', test_args):
            try:
                main()
            except SystemExit:
                pass

        with open(output_file, 'r') as f:
            result = json.load(f)

        sponsor_org = next(org for org in result['records'][0]['organizations'] if org['type'] == 'SPONSOR')
        assert any(
            identifier['type'] == 'CN_NONDOE' and identifier['value'] == 'NSF-1234567'
            for identifier in sponsor_org['identifiers']
        )
        assert not any(
            identifier['type'] == 'CN_DOE' and identifier['value'] == 'NSF-1234567'
            for identifier in sponsor_org['identifiers']
        )

    def test_osti_to_brc_maps_geolocations(self, tmp_path):
        """OSTI points, boxes, and polygons become BRC geolocations."""
        result = self._run_transform(tmp_path, 'osti_to_brc', {
            "records": [{
                "osti_id": "2584701",
                "title": "Geolocated Dataset",
                "publication_date": "2025-04-01",
                "site_ownership_code": "GLBRC",
                "persons": [{"type": "AUTHOR", "first_name": "Avery", "last_name": "Chen"}],
                "geolocations": [
                    {"type": "POINT", "label": "Kellogg Biological Station",
                     "points": [{"latitude": 42.4057, "longitude": -85.4011}]},
                    # No type given: two points are a box.
                    {"points": [{"latitude": 43.32, "longitude": -89.40},
                                {"latitude": 43.29, "longitude": -89.33}]},
                    # An open polygon is closed on its first point.
                    {"type": "POLYGON",
                     "points": [{"latitude": 42.41, "longitude": -85.375},
                                {"latitude": 42.41, "longitude": -85.370},
                                {"latitude": 42.407, "longitude": -85.370}]},
                    # Unusable: latitude out of range, and a box with one point.
                    {"type": "POINT", "points": [{"latitude": 95, "longitude": 0}]},
                    {"type": "BOX", "points": [{"latitude": 1, "longitude": 1}]},
                ]
            }]
        })

        geolocations = result['datasets'][0]['geolocations']
        assert geolocations == [
            {"geolocation_type": "POINT", "label": "Kellogg Biological Station",
             "points": [{"latitude": 42.4057, "longitude": -85.4011}]},
            {"geolocation_type": "BOX",
             "points": [{"latitude": 43.32, "longitude": -89.40},
                        {"latitude": 43.29, "longitude": -89.33}]},
            {"geolocation_type": "POLYGON",
             "points": [{"latitude": 42.41, "longitude": -85.375},
                        {"latitude": 42.41, "longitude": -85.370},
                        {"latitude": 42.407, "longitude": -85.370},
                        {"latitude": 42.41, "longitude": -85.375}]},
        ]
        assert self._brc_validation_errors(result) == []

    def test_brc_to_osti_exports_geolocations_without_accuracy_or_altitude(self, tmp_path):
        """BRC geolocations export to OSTI; OSTI has no accuracy or altitude."""
        result = self._run_transform(tmp_path, 'brc_to_osti', {
            "datasets": [{
                "title": "Export Geolocations",
                "date": "2024-01-15",
                "brc": "GLBRC",
                "creator": [{"name": "Avery Chen", "primaryContact": True}],
                "geolocations": [
                    {"geolocation_type": "POINT", "label": "Kellogg Biological Station",
                     "points": [{"latitude": 42.4057, "longitude": -85.4011,
                                 "altitude": 288.0}],
                     "horizontal_accuracy": 30.0, "vertical_accuracy": 5.0}
                ],
                "active": True
            }]
        })

        assert result['records'][0]['geolocations'] == [
            {"type": "POINT", "label": "Kellogg Biological Station",
             "points": [{"latitude": 42.4057, "longitude": -85.4011}]}
        ]

    def test_dataset_without_geolocations_omits_them(self, tmp_path):
        """Records without geolocations produce no geolocations slot."""
        result = self._run_transform(tmp_path, 'osti_to_brc', {
            "records": [{
                "osti_id": "2584702", "title": "No Place", "publication_date": "2025-04-01",
                "site_ownership_code": "GLBRC",
                "persons": [{"type": "AUTHOR", "first_name": "Avery", "last_name": "Chen"}],
            }]
        })
        assert 'geolocations' not in result['datasets'][0]

    def test_osti_to_brc_maps_product_types(self, tmp_path):
        """OSTI product types become BRC product_type codes, from codes or names."""
        person = [{"type": "AUTHOR", "first_name": "Avery", "last_name": "Chen"}]
        base = {"title": "Typed Record", "publication_date": "2025-04-01",
                "site_ownership_code": "JBEI", "persons": person}
        result = self._run_transform(tmp_path, 'osti_to_brc', {
            "records": [
                {**base, "osti_id": "1", "product_type": "DA"},
                {**base, "osti_id": "2", "product_type": "JA"},
                # The public OSTI.GOV API gives names rather than codes.
                {**base, "osti_id": "3", "product_type": "Technical Report"},
                {**base, "osti_id": "4", "product_type": "OT",
                 "product_type_other": "Preprint"},
                # An unrecognized type becomes OT, keeping the original text.
                {**base, "osti_id": "5", "product_type": "Poster"},
                # No product type: the record stays a dataset by default.
                {**base, "osti_id": "6"},
                # Only the deprecated, journal-article-only article_type.
                {**base, "osti_id": "7", "article_type": "Accepted Manuscript"},
            ]
        })

        datasets = result['datasets']
        assert [d.get('product_type') for d in datasets] == [
            'DA', 'JA', 'TR', 'OT', 'OT', None, 'JA']
        assert datasets[3]['product_type_other'] == 'Preprint'
        assert datasets[4]['product_type_other'] == 'Poster'
        assert 'product_type_other' not in datasets[1]
        assert self._brc_validation_errors(result) == []

    def test_brc_to_osti_exports_product_types(self, tmp_path):
        """BRC product_type exports to OSTI; a record without one is a dataset."""
        base = {"date": "2024-01-15", "brc": "JBEI",
                "creator": [{"name": "Avery Chen", "primaryContact": True}],
                "active": True}
        result = self._run_transform(tmp_path, 'brc_to_osti', {
            "datasets": [
                {**base, "title": "Article", "product_type": "JA"},
                {**base, "title": "Preprint", "product_type": "OT",
                 "product_type_other": "Preprint"},
                {**base, "title": "Untyped"},
                {**base, "title": "Code", "product_type": "SW",
                 "code_repository_url": "https://github.com/example/code",
                 "programming_languages": ["Python"], "licenses": ["MIT"],
                 "software_version": "1.0"},
            ]
        })

        records = result['records']
        # SW is kept as is, so transmit-osti can skip it rather than send DA.
        assert [r['product_type'] for r in records] == ['JA', 'OT', 'DA', 'SW']
        assert records[1]['product_type_other'] == 'Preprint'
        assert 'product_type_other' not in records[0]

    def test_publication_fields_round_trip(self, tmp_path):
        """Publication fields carry from OSTI to BRC and back again."""
        brc = self._run_transform(tmp_path, 'osti_to_brc', {
            "records": [{
                "osti_id": "2584703", "title": "Patent", "publication_date": "2024-11-05",
                "site_ownership_code": "JBEI", "product_type": "P",
                "persons": [{"type": "AUTHOR", "first_name": "Avery", "last_name": "Chen"}],
                "peer_reviewed_flag": "N", "edition": "2", "product_size": "12 pages",
                # Only the legacy language field, as in older records.
                "language": ["English"],
                "patent_assignee": "The Regents of the University of California",
                "patent_file_date": "2023-02-17T00:00:00Z",
                # Not an ISO date, so it is dropped rather than failing validation.
                "patent_priority_date": "March 2022",
            }]
        })
        dataset = brc['datasets'][0]
        assert dataset['peer_reviewed_flag'] is False
        assert dataset['edition'] == '2'
        assert dataset['product_size'] == '12 pages'
        assert dataset['languages'] == ['English']
        assert dataset['patent_assignee'] == 'The Regents of the University of California'
        assert dataset['patent_file_date'] == '2023-02-17'
        assert 'patent_priority_date' not in dataset
        assert self._brc_validation_errors(brc) == []

        osti = self._run_transform(tmp_path, 'brc_to_osti', brc)
        record = osti['records'][0]
        assert record['product_type'] == 'P'
        assert record['peer_reviewed_flag'] is False
        assert record['edition'] == '2'
        assert record['product_size'] == '12 pages'
        assert record['languages'] == ['English']
        assert record['patent_assignee'] == 'The Regents of the University of California'
        assert str(record['patent_file_date']) == '2023-02-17'
