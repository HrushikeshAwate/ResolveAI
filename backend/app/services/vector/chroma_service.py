import json
import re
from pathlib import Path

from app.core.config import settings


class LocalCollection:
    """Persisted lexical retrieval for a clearly labeled local demo."""
    def __init__(self) -> None:
        self.path = Path(settings.chroma_storage_path) / "local_chunks.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def _write(self, rows: dict) -> None:
        self.path.write_text(json.dumps(rows), encoding="utf-8")

    def add(self, ids, documents, metadatas) -> None:
        rows = self._read()
        for item_id, document, metadata in zip(ids, documents, metadatas):
            rows[item_id] = {"document": document, "metadata": metadata}
        self._write(rows)

    def delete(self, ids) -> None:
        rows = self._read()
        for item_id in ids:
            rows.pop(item_id, None)
        self._write(rows)

    def query(self, query_texts, n_results, where) -> dict:
        query_terms = set(re.findall(r"[a-z0-9_]+", query_texts[0].lower()))
        matches = []
        for row in self._read().values():
            metadata = row["metadata"]
            filters = where.get("$and", [where])
            if not all(all(metadata.get(key) == value for key, value in rule.items()) for rule in filters):
                continue
            terms = set(re.findall(r"[a-z0-9_]+", row["document"].lower()))
            distance = 1 - len(query_terms & terms) / max(len(query_terms), 1)
            matches.append((distance, row))
        matches.sort(key=lambda result: result[0])
        matches = matches[:n_results]
        return {
            "documents": [[result[1]["document"] for result in matches]],
            "metadatas": [[result[1]["metadata"] for result in matches]],
            "distances": [[result[0] for result in matches]],
        }


if settings.demo_mode:
    _collection = LocalCollection()
else:
    import chromadb
    from chromadb.utils import embedding_functions
    embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    _client = chromadb.PersistentClient(path=settings.chroma_storage_path)
    _collection = _client.get_or_create_collection(name="resolveai_documents", embedding_function=embedding_function)


def get_collection():
    return _collection


def add_document_chunks(
    document_id: int,
    organization_id: int,
    chunks: list[str],
    filename: str | None = None,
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
            **({"filename": filename} if filename else {}),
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
