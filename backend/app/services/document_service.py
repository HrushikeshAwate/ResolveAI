from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.document_config import (
    ALLOWED_EXTENSIONS,
    ALLOWED_MIME_TYPES,
    MAX_DOCUMENT_SIZE,
)
from app.models.document import Document
from app.models.user import User


def upload_document(
    file: UploadFile,
    current_user: User,
    db: Session,
) -> Document:
    # 1. Validate filename
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    original_filename = Path(file.filename).name

    # 2. Validate extension
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type",
        )

    # 3. Validate MIME type
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported MIME type",
        )

    # 4. Prepare storage directory
    storage_path = Path(settings.document_storage_path)
    storage_path.mkdir(parents=True, exist_ok=True)

    # 5. Generate safe physical filename
    stored_filename = f"{uuid4()}{extension}"
    stored_file_path = storage_path / stored_filename

    # 6. Save file while enforcing the size limit
    total_size = 0

    try:
        with stored_file_path.open("wb") as output_file:
            while True:
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_DOCUMENT_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail="File size exceeds the 10 MB limit",
                    )

                output_file.write(chunk)

    except HTTPException:
        stored_file_path.unlink(missing_ok=True)
        raise

    except Exception:
        stored_file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save document",
        )

    # 7. Create database record
    document = Document(
        user_id=current_user.id,
        organization_id=current_user.organization_id,
        filename=original_filename,
        stored_filename=stored_filename,
        file_type=file.content_type,
        file_size=total_size,
        status="uploaded",
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)

    except Exception:
        db.rollback()
        stored_file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create document record",
        )

    return document

