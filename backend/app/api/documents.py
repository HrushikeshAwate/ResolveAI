from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.document_processor import process_document
from app.services.document_service import upload_document


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document_endpoint(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = upload_document(
        file=file,
        current_user=current_user,
        db=db,
    )

    background_tasks.add_task(
        process_document_in_background,
        document.id,
    )

    return document


def process_document_in_background(document_id: int) -> None:
    from app.db.session import SessionLocal
    from app.models.document import Document

    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if document is None:
            return

        process_document(
            document=document,
            db=db,
        )

    finally:
        db.close()