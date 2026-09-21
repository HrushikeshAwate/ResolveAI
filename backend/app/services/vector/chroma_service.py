import chromadb
from chromadb.utils import embedding_functions

from app.core.config import settings


embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2",
)

_client = chromadb.PersistentClient(
    path=settings.chroma_storage_path,
)

_collection = _client.get_or_create_collection(
    name="resolveai_documents",
    embedding_function=embedding_function,
)


def get_collection():
    return _collection


def add_document_chunks(
    document_id: int,
    organization_id: int,
    chunks: list[str],
) -> None:
    if not chunks:
        return

    ids = [
        f"document-{document_id}-chunk-{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "document_id": document_id,
            "organization_id": organization_id,
            "chunk_index": index,
        }
        for index in range(len(chunks))
    ]

    _collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas,
    )

def search_document_chunks(
    query: str,
    organization_id: int,
    n_results: int = 5,
):
    return _collection.query(
        query_texts=[query],
        n_results=n_results,
        where={
            "organization_id": organization_id,
        },
    )


def search_document_chunks_by_document(
    query: str,
    organization_id: int,
    document_id: int,
    n_results: int = 5,
):
    return _collection.query(
        query_texts=[query],
        n_results=n_results,
        where={
            "$and": [
                {"organization_id": organization_id},
                {"document_id": document_id},
            ],
        },
    )