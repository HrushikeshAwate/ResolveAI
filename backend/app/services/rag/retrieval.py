from app.core.config import settings

from app.services.vector.chroma_service import (
    search_document_chunks,
    search_document_chunks_by_document,
)


def _format_results(result: dict) -> list[dict]:
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    results = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances,
    ):
        if distance > settings.rag_distance_threshold:
            continue

        results.append(
            {
                "document_id": metadata["document_id"],
                "organization_id": metadata["organization_id"],
                "chunk_index": metadata["chunk_index"],
                "filename": metadata.get("filename"),
                "content": document,
                "distance": distance,
                "citation": (
                    f"{metadata['filename']}#chunk:{metadata['chunk_index']}"
                    if metadata.get("filename")
                    else f"document:{metadata['document_id']}#chunk:{metadata['chunk_index']}"
                ),
            }
        )

    return results

def retrieve_for_organization(
    query: str,
    organization_id: int,
    n_results: int = 5,
) -> list[dict]:
    result = search_document_chunks(
        query=query,
        organization_id=organization_id,
        n_results=n_results,
    )

    return _format_results(result)


def retrieve_for_document(
    query: str,
    organization_id: int,
    document_id: int,
    n_results: int = 5,
) -> list[dict]:
    result = search_document_chunks_by_document(
        query=query,
        organization_id=organization_id,
        document_id=document_id,
        n_results=n_results,
    )

    return _format_results(result)


def retrieve_for_documents(
    query: str,
    organization_id: int,
    document_ids: list[int],
    n_results: int = 5,
) -> list[dict]:
    results = []
    for document_id in document_ids:
        results.extend(
            retrieve_for_document(
                query=query,
                organization_id=organization_id,
                document_id=document_id,
                n_results=n_results,
            )
        )
    results.sort(key=lambda chunk: chunk["distance"])
    return results[:n_results]
