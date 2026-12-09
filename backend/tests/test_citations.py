
import pytest

from backend.services.citation_service import (
    normalize_citations,
    extract_citation_ids,
    create_excerpt,
    validate_citations,
)


@pytest.fixture
def sources():
    return [
        {
            "source_id": "S1",
            "chunk_id": 101,
            "document_id": 10,
            "filename": "company_policy.pdf",
            "page_number": 3,
            "chunk_index": 0,
            "content": "Employees must follow security policies.",
            "similarity_score": 0.92,
        },
        {
            "source_id": "S2",
            "chunk_id": 102,
            "document_id": 20,
            "filename": "employee_handbook.docx",
            "page_number": None,
            "chunk_index": 0,
            "content": "Employees receive annual training.",
            "similarity_score": 0.87,
        },
    ]


def test_normalize_grouped_citations():
    result = normalize_citations("Company policy [S1, S2].")

    assert result == "Company policy [S1] [S2]."


def test_normalize_lowercase_citations():
    result = normalize_citations("Company policy [s1].")

    assert result == "Company policy [S1]."


def test_normalize_citations_with_spaces():
    result = normalize_citations("Company policy [ S1 ].")

    assert result == "Company policy [S1]."


def test_extract_single_citation():
    assert extract_citation_ids("Policy [S1]") == ["S1"]


def test_extract_multiple_citations():
    assert extract_citation_ids(
        "Policy [S1] Training [S2]"
    ) == ["S1", "S2"]


def test_extract_removes_duplicate_citations():
    assert extract_citation_ids(
        "[S1] [S2] [S1] [S2]"
    ) == ["S1", "S2"]


def test_extract_preserves_citation_order():
    assert extract_citation_ids(
        "[S2] [S1] [S2]"
    ) == ["S2", "S1"]


def test_extract_returns_empty_list_without_citations():
    assert extract_citation_ids(
        "Answer without citations"
    ) == []


def test_excerpt_preserves_short_content():
    assert create_excerpt(
        "Company security policy"
    ) == "Company security policy"


def test_excerpt_normalizes_whitespace():
    assert create_excerpt(
        "Company   security\npolicy"
    ) == "Company security policy"


def test_excerpt_truncates_long_content():
    result = create_excerpt("Company policy " * 100)

    assert len(result) <= 353
    assert result.endswith("...")


def test_valid_single_citation(sources):
    result = validate_citations(
        "Employees must follow security policies [S1].",
        sources,
    )

    assert result["is_valid"] is True
    assert result["citation_count"] == 1
    assert result["citation_ids"] == ["S1"]
    assert result["invalid_citation_ids"] == []


def test_valid_multiple_citations(sources):
    result = validate_citations(
        "Employees follow policies [S1] and receive training [S2].",
        sources,
    )

    assert result["is_valid"] is True
    assert result["citation_count"] == 2


def test_unknown_citation_is_rejected(sources):
    result = validate_citations(
        "Company policy [S99].",
        sources,
    )

    assert result["is_valid"] is False
    assert result["invalid_citation_ids"] == ["S99"]
    assert result["citation_count"] == 0


def test_mixed_valid_and_invalid_citations(sources):
    result = validate_citations(
        "Company policy [S1] [S99].",
        sources,
    )

    assert result["is_valid"] is False
    assert result["invalid_citation_ids"] == ["S99"]
    assert result["citation_count"] == 1


def test_missing_citations_are_rejected(sources):
    result = validate_citations(
        "Company policy without citations.",
        sources,
    )

    assert result["is_valid"] is False
    assert result["citation_count"] == 0


def test_zero_citation_is_rejected(sources):
    result = validate_citations(
        "Company policy [S0].",
        sources,
    )

    assert result["is_valid"] is False
    assert "S0" in result["invalid_citation_ids"]


def test_leading_zero_citation_is_rejected(sources):
    result = validate_citations(
        "Company policy [S01].",
        sources,
    )

    assert result["is_valid"] is False
    assert "S01" in result["invalid_citation_ids"]


def test_duplicate_citations_count_once(sources):
    result = validate_citations(
        "Policy [S1]. Security [S1].",
        sources,
    )

    assert result["is_valid"] is True
    assert result["citation_count"] == 1


def test_pdf_citation_generates_page_url(sources):
    result = validate_citations(
        "Company policy [S1].",
        sources,
    )

    source = result["cited_sources"][0]

    assert source["file_url"] == (
        "/api/v1/documents/10/file"
    )

    assert source["page_url"] == (
        "/api/v1/documents/10/file#page=3"
    )


def test_docx_citation_generates_file_url(sources):
    result = validate_citations(
        "Annual training [S2].",
        sources,
    )

    source = result["cited_sources"][0]

    assert source["file_url"] == (
        "/api/v1/documents/20/file"
    )

    assert source["page_url"] == source["file_url"]


def test_citation_contains_excerpt(sources):
    result = validate_citations(
        "Company policy [S1].",
        sources,
    )

    assert result["cited_sources"][0]["excerpt"] == (
        "Employees must follow security policies."
    )


def test_validation_does_not_modify_original_sources(sources):
    validate_citations("Company policy [S1].", sources)

    assert "excerpt" not in sources[0]
    assert "file_url" not in sources[0]
    assert "page_url" not in sources[0]


def test_citation_with_empty_sources():
    result = validate_citations(
        "Company policy [S1].",
        [],
    )

    assert result["is_valid"] is False
    assert result["citation_count"] == 0


def test_grouped_citations_are_validated(sources):
    result = validate_citations(
        "Company information [s1, s2].",
        sources,
    )

    assert result["is_valid"] is True
    assert result["citation_count"] == 2
    assert result["answer"] == (
        "Company information [S1] [S2]."
    )
