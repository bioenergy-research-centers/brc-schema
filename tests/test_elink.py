"""Tests for OSTI E-Link API retrieval functions."""

import json
import os
import tempfile
from pathlib import Path

import pytest

from brc_schema.util.elink import (
    OSTIRecordRetriever,
    OSTIRecordTransmitter,
    retrieve_osti_records,
    TransmitSummary,
    MultipleMatchesError,
    _format_osti_api_date,
    _parse_legacy_elink_xml,
)


# Skip integration tests if no API key is available
OSTI_API_KEY = os.environ.get('OSTI_API_KEY')
skip_if_no_api_key = pytest.mark.skipif(
    not OSTI_API_KEY,
    reason="OSTI_API_KEY environment variable not set"
)


class TestOSTIRecordRetriever:
    """Test the OSTIRecordRetriever class."""

    def test_init(self):
        """Test initialization."""
        retriever = OSTIRecordRetriever()
        assert retriever.api is not None

    def test_init_with_api_key(self):
        """Test initialization with API key."""
        retriever = OSTIRecordRetriever(api_key="test_key")
        assert retriever.api is not None

    def test_retrieve_records_by_site_code_tracks_origin_schemas(self, monkeypatch):
        """Combined site-code retrieval should keep records transform-compatible and traceable."""
        retriever = OSTIRecordRetriever(api_key="test_key")

        def fake_legacy_records(**kwargs):
            return (
                [{"osti_id": "111", "title": "Legacy record"}],
                {
                    "api": "legacy",
                    "origin_schema": "osti_elink1_xml",
                    "normalized_schema": "osti_schema",
                    "query_params": {"site_input_code": "GLBRC"},
                    "total_rows": 1,
                    "record_count": 1,
                },
            )

        def fake_elink2_records(**kwargs):
            return (
                [{"osti_id": 222, "title": "E-Link 2 record"}],
                {
                    "api": "elink2",
                    "origin_schema": "osti_elink2_json",
                    "normalized_schema": "osti_schema",
                    "query_params": {"site_ownership_code": "GLBRC"},
                    "total_rows": 1,
                    "record_count": 1,
                },
            )

        monkeypatch.setattr(retriever, "query_legacy_records", fake_legacy_records)
        monkeypatch.setattr(retriever, "query_elink2_records", fake_elink2_records)

        result = retriever.retrieve_records_by_site_code(
            site_code="glbrc",
            sources=("legacy", "elink2"),
        )

        assert result["source_query"]["site_code"] == "GLBRC"
        assert result["records"] == [
            {"osti_id": "111", "title": "Legacy record"},
            {"osti_id": 222, "title": "E-Link 2 record"},
        ]
        assert result["record_origins"] == [
            {
                "record_index": 0,
                "osti_id": "111",
                "source": "legacy",
                "origin_schema": "osti_elink1_xml",
                "normalized_schema": "osti_schema",
            },
            {
                "record_index": 1,
                "osti_id": 222,
                "source": "elink2",
                "origin_schema": "osti_elink2_json",
                "normalized_schema": "osti_schema",
            },
        ]

    def test_query_legacy_records_uses_site_code_and_entry_dates(self, monkeypatch):
        """Legacy API queries should use E-Link 1 query conventions."""
        retriever = OSTIRecordRetriever(api_key="test_key")
        captured = {}

        def fake_query(params):
            captured.update(params)
            return (
                [{"osti_id": "333", "title": "Legacy queried record"}],
                {"total_rows": 7},
            )

        monkeypatch.setattr(retriever, "_query_legacy_api", fake_query)

        records, metadata = retriever.query_legacy_records(
            site_code="CBI",
            product_type="Journal Article",
            entry_date_start="2026-01-02",
            entry_date_end="2026-02-03",
            rows=500,
            limit=10,
        )

        assert records == [{"osti_id": "333", "title": "Legacy queried record"}]
        assert captured["site_input_code"] == "CBI"
        assert captured["entry_date_start"] == "01/02/2026"
        assert captured["entry_date_end"] == "02/03/2026"
        assert captured["rows"] == 10
        assert metadata["api"] == "legacy"
        assert metadata["origin_schema"] == "osti_elink1_xml"
        assert metadata["total_rows"] == 7
        assert metadata["record_count"] == 1

    def test_query_public_records_tracks_public_origin_schema(self, monkeypatch):
        """Public fallback should be labeled separately from legacy E-Link 1."""
        retriever = OSTIRecordRetriever(api_key="test_key")
        captured = {}

        def fake_query(params):
            captured.update(params)
            return (
                [{"osti_id": "333", "title": "Public record"}],
                {"total_rows": 7},
            )

        monkeypatch.setattr(retriever, "_query_public_api", fake_query)

        records, metadata = retriever.query_public_records(
            site_code="CBI",
            entry_date_start="2026-01-02",
            rows=500,
            limit=10,
        )

        assert records == [{"osti_id": "333", "title": "Public record"}]
        assert captured["site_ownership_code"] == "CBI"
        assert captured["entry_date_start"] == "01/02/2026"
        assert metadata["api"] == "public"
        assert metadata["origin_schema"] == "osti_public_api_v1_json"

    def test_parse_legacy_elink_xml_normalizes_common_fields(self):
        """Legacy XML responses should become transform-friendly record dictionaries."""
        records = _parse_legacy_elink_xml(
            """
            <records>
              <record>
                <osti_id>123</osti_id>
                <site_input_code>CBI</site_input_code>
                <contract_nos>AC36-08GO28308</contract_nos>
                <originating_research_org>Oak Ridge National Laboratory</originating_research_org>
              </record>
            </records>
            """
        )

        assert records == [{
            "osti_id": "123",
            "site_ownership_code": "CBI",
            "doe_contract_number": "AC36-08GO28308",
            "research_orgs": "Oak Ridge National Laboratory",
        }]

    def test_format_osti_api_date_accepts_iso_and_passthrough(self):
        """CLI-friendly ISO dates should become OSTI API query dates."""
        assert _format_osti_api_date("2026-01-02") == "01/02/2026"
        assert _format_osti_api_date("01/02/2026") == "01/02/2026"

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_get_record_by_osti_id(self):
        """Test retrieving a record by OSTI ID."""
        retriever = OSTIRecordRetriever()
        record = retriever.get_record_by_osti_id(2584700)

        assert record is not None
        assert record.get('osti_id') == 2584700  # API returns int
        assert 'title' in record

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_get_record_by_doi(self):
        """Test retrieving a record by OSTI-format DOI."""
        retriever = OSTIRecordRetriever()
        # Use a known OSTI-format DOI (10.11578/XXXXXXX)
        record = retriever.get_record_by_doi("10.11578/2584700")

        assert record is not None
        assert record.get('osti_id') == 2584700  # API returns int
        assert 'title' in record
        # The DOI suffix matches the OSTI ID; the prefix is asserted loosely
        # because OSTI has re-minted records onto newer prefixes over time
        # (e.g. 10.11578/... -> 10.82250/...).
        assert str(record.get('doi', '')).endswith('/2584700')

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_get_record_by_doi_non_osti_format(self):
        """Test that non-OSTI DOI format returns None."""
        retriever = OSTIRecordRetriever()
        # Non-OSTI DOI should return None
        record = retriever.get_record_by_doi("10.1002/aesr.202500034")

        assert record is None

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_get_records_multiple(self):
        """Test retrieving multiple records."""
        retriever = OSTIRecordRetriever()
        records = retriever.get_records(
            osti_ids=[2584700]
        )

        assert len(records) == 1
        for record in records:
            assert 'osti_id' in record
            assert 'title' in record

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_save_records_to_file(self):
        """Test saving records to a file."""
        retriever = OSTIRecordRetriever()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_records.json"

            records = retriever.save_records_to_file(
                output_path=output_path,
                osti_ids=[2584700],
                pretty=True
            )

            assert len(records) == 1
            assert output_path.exists()

            # Verify the file structure
            with open(output_path, 'r') as f:
                data = json.load(f)

            assert 'records' in data
            assert isinstance(data['records'], list)
            assert len(data['records']) == len(records)


class TestConvenienceFunction:
    """Test the convenience function."""

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_retrieve_osti_records(self):
        """Test the convenience function."""
        records = retrieve_osti_records(
            osti_ids=[2584700]
        )

        assert len(records) == 1
        assert records[0].get('osti_id') == 2584700  # API returns int

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_retrieve_osti_records_with_output(self):
        """Test the convenience function with output file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_output.json"

            records = retrieve_osti_records(
                osti_ids=[2584700],
                output_file=output_path
            )

            assert len(records) == 1
            assert output_path.exists()

            # Verify the output file
            with open(output_path, 'r') as f:
                data = json.load(f)

            assert 'records' in data
            assert len(data['records']) == 1


class TestOSTIRecordTransmitter:
    """Test the OSTIRecordTransmitter class."""

    def test_init(self):
        """Test initialization."""
        transmitter = OSTIRecordTransmitter()
        assert transmitter.api is not None
        assert transmitter.dry_run is False
        assert transmitter.record_limit is None
        assert transmitter.skip_urls == ""
        assert transmitter.new_only is False
        assert isinstance(transmitter.summary, TransmitSummary)

    def test_init_with_api_key(self):
        """Test initialization with API key."""
        transmitter = OSTIRecordTransmitter(api_key="test_key")
        assert transmitter.api is not None

    def test_init_with_dry_run(self):
        """Test initialization with dry_run flag."""
        transmitter = OSTIRecordTransmitter(dry_run=True)
        assert transmitter.dry_run is True

    def test_init_with_api_url(self):
        """Test initialization with custom API URL."""
        transmitter = OSTIRecordTransmitter(
            api_url="https://test.example.com/api")
        assert transmitter.api is not None

    def test_post_records_handles_none_record_with_skip_filter(self):
        """None records should fail cleanly instead of crashing."""
        transmitter = OSTIRecordTransmitter(dry_run=True)
        transmitter.skip_urls = "github"

        summary = transmitter.post_records([None])

        assert summary.fail_count == 1
        assert summary.skip_count == 0
        assert "expected dict, got NoneType" in summary.fail_records[0]["error"]

    def test_post_records_skips_software_records(self, monkeypatch):
        """Software (SW) has no OSTI E-Link product type, so it is skipped."""
        transmitter = OSTIRecordTransmitter(dry_run=True)
        sent = []
        monkeypatch.setattr(
            transmitter, "transmit_osti_record",
            lambda record, idx: sent.append(record["title"]) or True)

        summary = transmitter.post_records([
            {"title": "Code", "product_type": "SW"},
            {"title": "Article", "product_type": "JA"},
        ])

        assert summary.skip_count == 1
        assert sent == ["Article"]

    def test_post_records_handles_non_dict_record_with_skip_filter(self):
        """Non-dict records should fail cleanly instead of crashing."""
        transmitter = OSTIRecordTransmitter(dry_run=True)
        transmitter.skip_urls = "github"

        summary = transmitter.post_records(["not-a-dict"])

        assert summary.fail_count == 1
        assert summary.skip_count == 0
        assert "expected dict, got str" in summary.fail_records[0]["error"]

    def test_post_records_with_zero_limit_processes_no_records(self, monkeypatch):
        """A zero record limit should prevent any records from being processed."""
        transmitter = OSTIRecordTransmitter(dry_run=True)
        transmitter.record_limit = 0
        processed_indexes = []

        def fake_transmit(record, index):
            processed_indexes.append(index)
            return record

        monkeypatch.setattr(transmitter, "transmit_osti_record", fake_transmit)

        summary = transmitter.post_records(
            [{"title": "Test", "product_type": "GD"}])

        assert processed_indexes == []
        assert summary.new_count == 0
        assert summary.update_count == 0
        assert summary.fail_count == 0
        assert summary.skip_count == 0

    @pytest.mark.integration
    @skip_if_no_api_key
    def test_transmit_dry_run(self):
        """Test transmit with dry_run flag (should not create records)."""
        transmitter = OSTIRecordTransmitter(dry_run=True)
        transmitter.record_limit = 1

        # Create a minimal test record
        test_records = [{
            "title": "Test Dataset - Dry Run",
            "site_ownership_code": "TEST",
            "product_type": "GD"
        }]

        summary = transmitter.post_records(test_records)

        # In dry run mode, it should count as a new record but not actually create it
        assert isinstance(summary, TransmitSummary)
        assert summary.new_count + summary.update_count + \
            summary.fail_count + summary.skip_count > 0


class TestTransmitSummary:
    """Test the TransmitSummary class."""

    def test_init(self):
        """Test TransmitSummary initialization."""
        summary = TransmitSummary()
        assert summary.new_count == 0
        assert summary.update_count == 0
        assert summary.fail_count == 0
        assert summary.skip_count == 0
        assert summary.pass_records == []
        assert summary.fail_records == []

    def test_add_new(self):
        """Test adding a new record to summary."""
        summary = TransmitSummary()
        test_record = {"title": "Test", "osti_id": 123}
        summary.add_new(0, test_record)

        assert summary.new_count == 1
        assert len(summary.pass_records) == 1
        assert summary.pass_records[0]["index"] == 0
        assert summary.pass_records[0]["record"] == test_record

    def test_add_update(self):
        """Test adding an updated record to summary."""
        summary = TransmitSummary()
        test_record = {"title": "Test", "osti_id": 123}
        summary.add_update(1, test_record)

        assert summary.update_count == 1
        assert len(summary.pass_records) == 1

    def test_add_fail(self):
        """Test adding a failed record to summary."""
        summary = TransmitSummary()
        test_record = {"title": "Test"}
        error_msg = "Test error"
        summary.add_fail(2, test_record, error_msg)

        assert summary.fail_count == 1
        assert len(summary.fail_records) == 1
        assert summary.fail_records[0]["index"] == 2
        assert summary.fail_records[0]["error"] == error_msg

    def test_add_skip(self):
        """Test adding a skipped record to summary."""
        summary = TransmitSummary()
        test_record = {"title": "Test"}
        summary.add_skip(3, test_record)

        assert summary.skip_count == 1

    def test_message(self):
        """Test summary message generation."""
        summary = TransmitSummary()
        summary.add_new(0, {})
        summary.add_update(1, {})
        summary.add_fail(2, {}, "error")
        summary.add_skip(3, {})

        message = summary.message()
        assert "New: 1" in message
        assert "Updated: 1" in message
        assert "Failed: 1" in message
        assert "Skipped: 1" in message

    def test_failures(self):
        """Test failures list generation."""
        summary = TransmitSummary()
        test_record = {"title": "Test Title", "doi": "10.1234/test"}
        summary.add_fail(0, test_record, "Test error message")

        failures = summary.failures()
        assert len(failures) == 1
        assert "Record Index: (0)" in failures[0]
        assert "Test error message" in failures[0]
        assert "Test Title" in failures[0]


class TestMultipleMatchesError:
    """Test the MultipleMatchesError exception."""

    def test_init(self):
        """Test MultipleMatchesError initialization."""
        error = MultipleMatchesError(5)
        assert error.count == 5
        assert "Expected 0 or 1 match, found 5" in str(error)
