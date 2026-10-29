from datetime import datetime, timezone
from pathlib import Path

from app.services.vector.chroma_service import add_document_chunks

from sqlalchemy.orm import Session

from app.core.document_status import FAILED, INDEXED, PROCESSING
from app.core.config import settings
from app.models.document import Document
from app.models.document_processing import DocumentProcessing
from app.services.chunker import chunk_text
from app.services.document_extractor import extract_text


def process_document(
    document: Document,
    db: Session,
) -> DocumentProcessing:
    processing = DocumentProcessing(
        document_id=document.id,
        user_id=document.user_id,
        status=PROCESSING,
        chunk_count=0,
        started_at=datetime.now(timezone.utc),
    )

    db.add(processing)

    document.status = PROCESSING

    db.commit()
    db.refresh(processing)

    file_path = Path(settings.document_storage_path) / document.stored_filename

    try:
        text = extract_text(
            file_path=file_path,
            file_type=document.file_type,
        )

        chunks = chunk_text(text)

        add_document_chunks(
            document_id=document.id,
            organization_id=document.organization_id,
            chunks=chunks,
            filename=document.filename,
        )

        processing.chunk_count = len(chunks)
        processing.status = INDEXED

        document.status = INDEXED

        processing.completed_at = datetime.now(timezone.utc)
        document.processed_at = processing.completed_at

        db.commit()
        db.refresh(processing)

        return processing

    except Exception as exc:
        processing.status = FAILED
        processing.error_message = str(exc)

        document.status = FAILED

        processing.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(processing)

        raise


def find_stored_filename(document: Document) -> str:
    storage_path = Path(settings.document_storage_path)

    matches = list(
        storage_path.glob(f"*{Path(document.filename).suffix.lower()}")
    )

    if not matches:
        raise FileNotFoundError(
            f"Stored file not found for document {document.id}"
        )

    return matches[-1].name
