"""Tests for transform module path resolution."""

from click.testing import CliRunner

from brc_schema.cli import main
from brc_schema.transform import TransformationError, do_transform, set_up_transformer


def test_set_up_transformer_uses_package_relative_paths(monkeypatch, tmp_path):
    """Transformer setup should not depend on the current working directory."""
    monkeypatch.chdir(tmp_path)

    transformer = set_up_transformer("osti_to_brc")

    assert transformer.source_schemaview is not None
    assert transformer.target_schemaview is not None


class FailingTransformer:
    def map_object(self, input_obj, source_type):
        raise ValueError("bad transform input")


def test_do_transform_raises_exception_instead_of_exiting():
    """Library callers should receive a normal exception on transform failure."""
    transformer = FailingTransformer()

    try:
        do_transform(transformer, {}, "records")
    except TransformationError as e:
        assert "Error during transformation: bad transform input" == str(e)
    else:
        raise AssertionError("Expected TransformationError")


def test_cli_transform_converts_transformation_error_to_click_exception(tmp_path, monkeypatch):
    """CLI should report transformation failures without exposing SystemExit from the library."""
    input_file = tmp_path / "input.yaml"
    output_file = tmp_path / "output.yaml"
    input_file.write_text("records: []\n", encoding="utf-8")

    def fail_transform(*args, **kwargs):
        raise TransformationError(
            "Error during transformation: bad transform input")

    monkeypatch.setattr("brc_schema.cli.do_transform", fail_transform)

    runner = CliRunner()
    result = runner.invoke(
        main,
        ["transform", "-T", "osti_to_brc", "-o",
            str(output_file), str(input_file)],
    )

    assert result.exit_code != 0
    assert "Error during transformation: bad transform input" in result.output


def test_dataset_url_spaces_are_percent_encoded():
    """A raw space makes dataset_url an invalid URI; other characters are kept."""
    from brc_schema.transform import build_brc_dataset_url

    assert build_brc_dataset_url(
        "https://labkey.ornl.gov/CBI/Public Data/begin.view?", None
    ) == "https://labkey.ornl.gov/CBI/Public%20Data/begin.view?"
    assert build_brc_dataset_url(None, ["https://a.org/p?x=1&y=a%20b#f"]) == "https://a.org/p?x=1&y=a%20b#f"


def test_product_type_helpers_accept_codes_and_names():
    """OSTI product types may arrive as codes or names; unknown ones become OT."""
    from brc_schema.transform import (
        build_brc_product_type,
        build_brc_product_type_other,
        build_osti_product_type,
    )

    assert build_brc_product_type("ja") == "JA"
    assert build_brc_product_type("Journal Article") == "JA"
    assert build_brc_product_type("Thesis/Dissertation") == "TD"
    assert build_brc_product_type(" Dataset ") == "DA"
    assert build_brc_product_type("Poster") == "OT"
    assert build_brc_product_type(None) is None
    assert build_brc_product_type("") is None
    # Names as the public OSTI.GOV API gives them, including HTML escapes.
    assert build_brc_product_type("S&amp;T Accomplishment Report") == "AR"
    # DOE CODE entries in the public API; SW is a BRC-only code.
    assert build_brc_product_type("Software") == "SW"
    assert build_brc_product_type("sw") == "SW"
    # Older records may carry only the journal-article-only article_type.
    assert build_brc_product_type(None, "Accepted Manuscript") == "JA"
    assert build_brc_product_type("TR", "Accepted Manuscript") == "TR"

    assert build_brc_product_type_other("Poster", None) == "Poster"
    assert build_brc_product_type_other("Software", None) is None
    assert build_brc_product_type_other("Grant Proposal", None) == "Grant Proposal"
    assert build_brc_product_type_other("OT", "Preprint") == "Preprint"
    assert build_brc_product_type_other("JA", None) is None

    assert build_osti_product_type(None) == "DA"
    assert build_osti_product_type("TR") == "TR"
    # SW passes through so transmit-osti can skip it, not send it as DA.
    assert build_osti_product_type("SW") == "SW"


def test_publication_field_helpers():
    """Flags, languages, and optional dates are normalized from OSTI values."""
    from brc_schema.transform import (
        build_brc_flag,
        build_brc_languages,
        build_brc_optional_date,
    )

    assert build_brc_flag(True) is True
    assert build_brc_flag("Y") is True
    assert build_brc_flag("false") is False
    assert build_brc_flag("") is None
    assert build_brc_flag(None) is None

    assert build_brc_languages(["English", "English"], None) == ["English"]
    assert build_brc_languages(None, "English") == ["English"]
    assert build_brc_languages([], []) is None

    assert build_brc_optional_date("2023-02-17T00:00:00Z") == "2023-02-17"
    assert build_brc_optional_date("7/6/2022") is None
    assert build_brc_optional_date(None) is None


def test_brc_only_product_types_match_transmit_skip_list():
    """transmit-osti must skip exactly the product types OSTI E-Link lacks."""
    from brc_schema.transform import BRC_ONLY_PRODUCT_TYPES
    from brc_schema.util.elink import BRC_ONLY_PRODUCT_TYPES as SKIPPED

    assert set(BRC_ONLY_PRODUCT_TYPES) == set(SKIPPED)
