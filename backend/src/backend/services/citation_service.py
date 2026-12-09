
import re


CITATION_PATTERN = re.compile(
    r"\[(S[1-9]\d*)\]"
)

CITATION_GROUP_PATTERN = re.compile(
    r"\[\s*(S\d+(?:\s*,\s*S\d+)*)\s*\]",
    re.IGNORECASE,
)

MAX_EXCERPT_LENGTH = 350


def normalize_citations(answer: str) -> str:

    def replace_group(match):

        identifiers = [
            item.strip().upper()
            for item in match.group(1).split(",")
        ]

        return " ".join(
            f"[{identifier}]"
            for identifier in identifiers
        )

    return CITATION_GROUP_PATTERN.sub(
        replace_group,
        answer,
    )


def extract_citation_ids(
    answer: str,
) -> list[str]:

    identifiers = CITATION_PATTERN.findall(
        answer
    )

    # Remove duplicates while preserving order

    return list(dict.fromkeys(identifiers))


def create_excerpt(
    content: str,
    max_length: int = MAX_EXCERPT_LENGTH,
) -> str:

    content = " ".join(content.split())

    if len(content) <= max_length:
        return content

    excerpt = content[:max_length]

    boundary = excerpt.rfind(" ")

    if boundary > max_length // 2:
        excerpt = excerpt[:boundary]

    return excerpt.rstrip() + "..."


def validate_citations(
    answer: str,
    sources: list[dict],
) -> dict:

    answer = normalize_citations(answer)

    cited_ids = extract_citation_ids(answer)

    source_map = {
        source["source_id"]: source
        for source in sources
    }

    invalid_ids = [
        source_id
        for source_id in cited_ids
        if source_id not in source_map
    ]

    malformed_ids = [
        source_id
        for source_id in re.findall(
            r"\[(S\d+)\]", answer
        )
        if not CITATION_PATTERN.fullmatch(
            f"[{source_id}]"
        )
    ]

    invalid_ids = list(
        dict.fromkeys(
            invalid_ids + malformed_ids
        )
    )

    cited_sources = []

    for source_id in cited_ids:

        if source_id not in source_map:
            continue

        source = dict(source_map[source_id])

        document_id = source["document_id"]

        page_number = source["page_number"]

        file_url = (
            f"/api/v1/documents/"
            f"{document_id}/file"
        )

        source["excerpt"] = create_excerpt(
            source["content"]
        )

        source["file_url"] = file_url

        source["page_url"] = (
            f"{file_url}#page={page_number}"
            if page_number is not None
            else file_url
        )

        cited_sources.append(source)

    return {
        "answer": answer,
        "is_valid": (
            bool(cited_ids)
            and not invalid_ids
        ),
        "citation_ids": cited_ids,
        "invalid_citation_ids": invalid_ids,
        "cited_sources": cited_sources,
        "citation_count": len(cited_sources),
    }
