"""Tests for the stub LinkML schema of DOE CODE software records."""

import json
from pathlib import Path

from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "src" / "brc_schema" / "schema" / "doecode_schema.yaml"
# The ADhunter record (JBEI), from the public DOE CODE API on 2026-12-03,
# with personal email addresses blanked.
FIXTURE = ROOT / "tests" / "fixtures" / "doecode_167404.json"


def _errors(instance, target_class):
    validator = Validator(
        schema=str(SCHEMA_PATH),
        validation_plugins=[JsonschemaValidationPlugin(closed=True)],
    )
    report = validator.validate(instance, target_class=target_class)
    return [result.message for result in report.results]


def test_single_record_fixture_validates():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert _errors(data, "SingleRecordResult") == []


def test_search_results_wrapper_validates():
    record = json.loads(FIXTURE.read_text(encoding="utf-8"))["metadata"]
    results = {"num_found": 1, "start": 0, "docs": [record]}
    assert _errors(results, "SearchResults") == []


def test_project_type_on_is_not_read_as_boolean():
    """YAML reads a bare ON as true; the enum must keep it as the code ON."""
    record = {"code_id": 1, "project_type": "ON"}
    assert _errors({"docs": [record]}, "SearchResults") == []


def test_unknown_fields_and_codes_are_rejected():
    record = {"code_id": 1, "project_type": "XX", "unexpected": True}
    errors = _errors({"docs": [record]}, "SearchResults")
    assert any("'XX' is not one of" in e for e in errors)
    assert any("unexpected" in e for e in errors)
