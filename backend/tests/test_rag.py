from app.services.rag.retrieval import (
    _format_results,
    retrieve_for_document,
)
from app.services.vector.chroma_service import (
    add_document_chunks,
    get_collection,
)


def test_format_results_with_citation():
    result = {
        "documents": [
            [
                "ResolveAI stores document chunks in ChromaDB.",
            ]
        ],
        "metadatas": [
            [
                {
                    "document_id": 10,
                    "organization_id": 2,
                    "chunk_index": 3,
                    "filename": "architecture.md",
                }
            ]
        ],
        "distances": [
            [0.4]
        ],
    }

    formatted = _format_results(result)

    assert len(formatted) == 1
    assert formatted[0]["document_id"] == 10
    assert formatted[0]["organization_id"] == 2
    assert formatted[0]["chunk_index"] == 3
    assert formatted[0]["filename"] == "architecture.md"
    assert formatted[0]["content"] == (
        "ResolveAI stores document chunks in ChromaDB."
    )
    assert formatted[0]["distance"] == 0.4
    assert formatted[0]["citation"] == "architecture.md#chunk:3"


def test_document_retrieval_isolation():
    collection = get_collection()

    add_document_chunks(
        5000,
        1,
        ["Organization one document about PostgreSQL databases."],
    )

    add_document_chunks(
        5001,
        2,
        ["Organization two document about ChromaDB embeddings."],
    )

    try:
        results = retrieve_for_document(
            query="Where are embeddings stored?",
            organization_id=1,
            document_id=5000,
            n_results=5,
        )

        assert all(
            result["organization_id"] == 1
            and result["document_id"] == 5000
            for result in results
        )

    finally:
        collection.delete(
            ids=[
                "document-5000-chunk-0",
                "document-5001-chunk-0",
            ]
        )


def test_unrelated_query_returns_no_context():
    collection = get_collection()

    add_document_chunks(
        5002,
        1,
        ["This document discusses PostgreSQL database design."],
    )

    try:
        results = retrieve_for_document(
            query="What is the capital of France?",
            organization_id=1,
            document_id=5002,
            n_results=5,
        )

        assert results == []

    finally:
        collection.delete(
            ids=["document-5002-chunk-0"],
        )