import json
import pytest
from cffconvert import Citation


def _base_cff(version, extra_yaml):
    required_1_1 = ""
    if version == "1.1.0":
        required_1_1 = 'date-released: 2024-01-01\nversion: "1.0.0"\n'
    return (
        f'cff-version: "{version}"\n'
        f"{required_1_1}"
        'message: "Test identifiers conversion"\n'
        'title: "Test title"\n'
        "authors:\n"
        '  - name: "Test author"\n'
        f"{extra_yaml}"
    )


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.1.0", "1.2.0", "1.3.0"])
def test_multiple_doi_identifiers_preserved_in_order(version):
    desc_0 = "" if version == "1.1.0" else "    description: Version 0.1.0\n"
    desc_1 = "" if version == "1.1.0" else "    description: Version 0.1.1\n"
    cffstr = _base_cff(
        version,
        "identifiers:\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1234\n"
        f"{desc_0}"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1235\n"
        f"{desc_1}"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    expected = [
        "https://doi.org/10.5281/zenodo.1234",
        "https://doi.org/10.5281/zenodo.1235"
    ]
    assert json.loads(citation.as_schemaorg())["identifier"] == expected
    assert json.loads(citation.as_codemeta())["identifier"] == expected


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.2.0", "1.3.0"])
def test_multiple_doi_identifiers_reversed_order(version):
    cffstr = _base_cff(
        version,
        "identifiers:\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1235\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1234\n"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    expected = [
        "https://doi.org/10.5281/zenodo.1235",
        "https://doi.org/10.5281/zenodo.1234"
    ]
    assert json.loads(citation.as_schemaorg())["identifier"] == expected
    assert json.loads(citation.as_codemeta())["identifier"] == expected


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.2.0", "1.3.0"])
def test_duplicate_doi_identifiers_deduplicated(version):
    cffstr = _base_cff(
        version,
        "identifiers:\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1234\n"
        "    description: First entry\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1234\n"
        "    description: Duplicate entry\n"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    assert json.loads(citation.as_schemaorg())["identifier"] == "https://doi.org/10.5281/zenodo.1234"
    assert json.loads(citation.as_codemeta())["identifier"] == "https://doi.org/10.5281/zenodo.1234"


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.2.0", "1.3.0"])
def test_identifiers_doi_precedence_over_top_level_doi(version):
    cffstr = _base_cff(
        version,
        "doi: 10.5281/zenodo.0001\n"
        "identifiers:\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1234\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1235\n"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    expected = [
        "https://doi.org/10.5281/zenodo.1234",
        "https://doi.org/10.5281/zenodo.1235"
    ]
    assert json.loads(citation.as_schemaorg())["identifier"] == expected
    assert json.loads(citation.as_codemeta())["identifier"] == expected


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.2.0", "1.3.0"])
def test_mixed_identifier_types_doi_swh_other_url(version):
    cffstr = _base_cff(
        version,
        "identifiers:\n"
        "  - type: doi\n"
        "    value: 10.5281/zenodo.1234\n"
        "  - type: swh\n"
        "    value: swh:1:dir:bc28f45702579209738735b012a8711351478028\n"
        "  - type: other\n"
        "    value: ascl:1234.567\n"
        "  - type: url\n"
        "    value: https://example.org/software\n"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    expected = [
        "https://doi.org/10.5281/zenodo.1234",
        "swh:1:dir:bc28f45702579209738735b012a8711351478028",
        "ascl:1234.567"
    ]
    schemaorg_data = json.loads(citation.as_schemaorg())
    codemeta_data = json.loads(citation.as_codemeta())
    assert schemaorg_data["identifier"] == expected
    assert schemaorg_data["url"] == "https://example.org/software"
    assert codemeta_data["identifier"] == expected
    assert codemeta_data["url"] == "https://example.org/software"


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.2.0", "1.3.0"])
def test_top_level_doi_retained_with_non_doi_identifiers(version):
    cffstr = _base_cff(
        version,
        "doi: 10.5281/zenodo.1234\n"
        "identifiers:\n"
        "  - type: swh\n"
        "    value: swh:1:dir:bc28f45702579209738735b012a8711351478028\n"
        "  - type: url\n"
        "    value: https://example.org/software\n"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    expected = [
        "swh:1:dir:bc28f45702579209738735b012a8711351478028",
        "https://doi.org/10.5281/zenodo.1234"
    ]
    schemaorg_data = json.loads(citation.as_schemaorg())
    codemeta_data = json.loads(citation.as_codemeta())
    assert schemaorg_data["identifier"] == expected
    assert schemaorg_data["url"] == "https://example.org/software"
    assert codemeta_data["identifier"] == expected
    assert codemeta_data["url"] == "https://example.org/software"


@pytest.mark.lib
@pytest.mark.schemaorg
@pytest.mark.codemeta
@pytest.mark.parametrize("version", ["1.2.0", "1.3.0"])
def test_top_level_doi_retained_with_url_only_identifiers(version):
    cffstr = _base_cff(
        version,
        "doi: 10.5281/zenodo.1234\n"
        "identifiers:\n"
        "  - type: url\n"
        "    value: https://example.org/software\n"
    )
    citation = Citation(cffstr)
    citation.validate(verbose=False)

    assert json.loads(citation.as_schemaorg())["identifier"] == "https://doi.org/10.5281/zenodo.1234"
    assert json.loads(citation.as_codemeta())["identifier"] == "https://doi.org/10.5281/zenodo.1234"
