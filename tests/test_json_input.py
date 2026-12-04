"""JSON input is loaded in memory, with no YAML copy written (issue #167)."""

import json
import os
import shutil
import stat
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from brc_schema.cli import main
from brc_schema.util.io import convert_json_to_yaml, load_input, load_json_input

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _folder_state(folder):
    return {p.name: p.read_bytes() for p in folder.iterdir()}


def _transform(input_file, output_file):
    return CliRunner().invoke(
        main,
        ["transform", "-T", "osti_to_brc", "--no-taxon-lookup",
         "-o", str(output_file), str(input_file)],
    )


def test_transform_json_input_leaves_its_folder_unchanged(tmp_path):
    """No YAML copy is written, and a same-named YAML file is not replaced."""
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    shutil.copy(FIXTURES / "2439925.json", input_dir)
    (input_dir / "2439925.yaml").write_text("not: the transform's\n", encoding="utf-8")
    before = _folder_state(input_dir)

    output_file = tmp_path / "out.yaml"
    result = _transform(input_dir / "2439925.json", output_file)

    assert result.exit_code == 0, result.output
    assert _folder_state(input_dir) == before
    assert yaml.safe_load(output_file.read_text(encoding="utf-8"))["datasets"]


@pytest.mark.skipif(
    os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0),
    reason="needs POSIX permissions and a non-root user",
)
def test_transform_reads_json_from_read_only_folder(tmp_path):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    shutil.copy(FIXTURES / "2439925.json", input_dir)
    input_dir.chmod(stat.S_IRUSR | stat.S_IXUSR)
    try:
        result = _transform(input_dir / "2439925.json", tmp_path / "out.json")
    finally:
        input_dir.chmod(stat.S_IRWXU)
    assert result.exit_code == 0, result.output
    assert json.loads((tmp_path / "out.json").read_text())["datasets"]


def test_transform_json_with_characters_yaml_rejects(tmp_path):
    """Real OSTI records can hold characters a YAML loader refuses.

    A C1 control character (U+0093, a mis-decoded curly quote seen in a CBI
    record) and a character outside the Basic Multilingual Plane written as
    an escaped surrogate pair both used to stop the transform.
    """
    record = {
        "osti_id": "1",
        "title": "Spin \U0001d441 states",
        "publication_date": "2024-01-01",
        "sponsor_orgs": ["Sponsor \u0093Office\u0094"],
    }
    input_file = tmp_path / "input.json"
    # ensure_ascii=True writes the escapes 𝑁 and \u0093.
    input_file.write_text(json.dumps([record], ensure_ascii=True), encoding="utf-8")

    output_file = tmp_path / "out.json"
    result = _transform(input_file, output_file)

    assert result.exit_code == 0, result.output
    dataset = json.loads(output_file.read_text(encoding="utf-8"))["datasets"][0]
    assert dataset["title"] == "Spin \U0001d441 states"
    assert sorted(_folder_state(tmp_path)) == ["input.json", "out.json"]


def test_transmit_osti_json_input_leaves_its_folder_unchanged(tmp_path, monkeypatch):
    captured = {}

    class FakeTransmitter:
        def __init__(self, api_key=None, api_url=None, dry_run=False):
            self.record_limit = None
            self.skip_urls = ""
            self.new_only = False

        def post_records(self, records):
            captured["records"] = records

            class Summary:
                new_count = update_count = fail_count = skip_count = 0

                @staticmethod
                def message():
                    return "Transmit Summary - New: 0, Updated: 0, Skipped: 0, Failed: 0"

                @staticmethod
                def failures():
                    return []

            return Summary()

    monkeypatch.setattr("brc_schema.cli.OSTIRecordTransmitter", FakeTransmitter)
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    # A plain list is wrapped in a records container, as before.
    (input_dir / "records.json").write_text(
        json.dumps([{"title": "Test Dataset"}]), encoding="utf-8")
    before = _folder_state(input_dir)

    result = CliRunner().invoke(
        main, ["transmit-osti", "--dry-run", str(input_dir / "records.json")])

    assert result.exit_code == 0, result.output
    assert len(captured["records"]) == 1
    assert _folder_state(input_dir) == before


def test_load_input(tmp_path):
    listed = tmp_path / "list.json"
    listed.write_text(json.dumps([{"title": "a"}]), encoding="utf-8")
    assert load_input(listed) == {"records": [{"title": "a"}]}
    assert load_json_input(listed, wrap_in_records=False) == [{"title": "a"}]

    wrapped = tmp_path / "wrapped.json"
    wrapped.write_text(json.dumps({"records": []}), encoding="utf-8")
    assert load_input(wrapped) == {"records": []}

    # Raw tabs and newlines inside JSON strings are accepted.
    raw = tmp_path / "raw.json"
    raw.write_text('[{"title": "a\tb\nc"}]', encoding="utf-8")
    assert load_input(raw) == {"records": [{"title": "a\tb\nc"}]}

    as_yaml = tmp_path / "in.yaml"
    as_yaml.write_text("records:\n  - title: a\n", encoding="utf-8")
    assert load_input(as_yaml) == {"records": [{"title": "a"}]}
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "in.yaml", "list.json", "raw.json", "wrapped.json"]


def test_convert_json_to_yaml_still_writes_beside_input(tmp_path):
    """Direct callers of convert_json_to_yaml keep its behavior."""
    input_file = tmp_path / "list.json"
    input_file.write_text(json.dumps([{"title": "a"}]), encoding="utf-8")
    yaml_path = convert_json_to_yaml(str(input_file))
    assert yaml_path == str(tmp_path / "list.yaml")
    assert yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) == {
        "records": [{"title": "a"}]}
