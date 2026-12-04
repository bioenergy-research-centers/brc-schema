# Tests Directory

This directory contains all tests for the brc-schema project.

## Structure

- **`fixtures/`** - Reference data files used in tests
  - `2439925.json`, `2439925.yaml` - Sample OSTI record
  - `2439925_brc.yaml` - Sample BRC format record
  - `shewanella.json`, `shewanella.yaml` - Sample OSTI record for Shewanella dataset
  - `shewanella_brc.yaml` - Sample BRC format record for Shewanella
  - `osti_public_records.json` - Records as returned by the public OSTI.GOV API
  - `doecode_167404.json` - Sample DOE CODE software record

- **Python unit tests:**
  - `conftest.py` - Shared fixtures; routes taxonomy lookups to an offline fake
  - `test_cli.py` - Tests for CLI commands (`retrieve-osti-site`, `transmit-osti`)
  - `test_data.py` - Tests for data validation
  - `test_doecode_schema.py` - Tests for the DOE CODE schema stub
  - `test_elink.py` - Tests for OSTI ELINK API integration
  - `test_io.py` - Tests for input/output functionality
  - `test_json_input.py` - Tests that JSON input is read in memory
  - `test_osti_public_api.py` - Tests for public OSTI.GOV API records
  - `test_species.py` - Tests for species and taxon mapping
  - `test_taxonomy.py` - Tests for NCBI Taxonomy lookups
  - `test_transform_module.py` - Tests for transform helpers and setup
  - `test_transforms.py` - Tests for transformation functionality (OSTI ↔ BRC)
  - `test_update_organisms.py` - Tests for `scripts/update_organisms_from_feeds.py`

- **Integration test scripts:**
  - `test_formats.sh` - Tests various output format options (JSON, YAML, YML)
  - `validation_test.sh` - Validates JSON vs YAML transformation outputs
  - `test_skip_demo.sh` - Tests behavior when OSTI_API_KEY is not set

- **Documentation:**
  - `test_cli_syntax.txt` - Examples of CLI usage patterns

## Running Tests

### Python Unit Tests

Run all Python tests:
```bash
uv run pytest
```

Run specific test file:
```bash
uv run pytest tests/test_transforms.py
```

Run with verbose output:
```bash
uv run pytest -v
```

### Integration Tests

Run format validation test:
```bash
cd tests && ./test_formats.sh
```

Run validation test:
```bash
cd tests && ./validation_test.sh
```

Run OSTI API skip test (from the repository root):
```bash
./tests/test_skip_demo.sh
```

## Notes

- Test scripts automatically use fixture files from the `fixtures/` directory
- Temporary test outputs are written to `/tmp/` to keep the workspace clean
- Python unit tests create their own temporary test data using pytest's `tmp_path` fixture
