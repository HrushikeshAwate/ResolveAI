from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.conversation import Conversation
from app.models.document import Document
from app.models.user import User


def create_conversation(
    db: Session,
    current_user: User,
    title: str | None = None,
    document_ids: list[int] | None = None,
) -> Conversation:
    selected_ids = list(dict.fromkeys(document_ids or []))
    validate_user_documents(db, current_user, selected_ids)
    conversation = Conversation(
        user_id=current_user.id,
        organization_id=current_user.organization_id,
        title=title,
        document_ids=selected_ids,
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def validate_user_documents(db: Session, current_user: User, document_ids: list[int]) -> None:
    if not document_ids:
        return
    owned_ids = {
        row[0]
        for row in db.query(Document.id).filter(
            Document.id.in_(document_ids),
            Document.user_id == current_user.id,
            Document.organization_id == current_user.organization_id,
        ).all()
    }
    if owned_ids != set(document_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more selected documents were not found",
        )


def update_conversation_documents(
    db: Session,
    conversation: Conversation,
    current_user: User,
    document_ids: list[int],
) -> Conversation:
    selected_ids = list(dict.fromkeys(document_ids))
    validate_user_documents(db, current_user, selected_ids)
    conversation.document_ids = selected_ids
    db.commit()
    db.refresh(conversation)
    return conversation


def get_user_conversations(
    db: Session,
    current_user: User,
) -> list[Conversation]:
    return (
        db.query(Conversation)
        .filter(
            Conversation.user_id == current_user.id,
            Conversation.organization_id == current_user.organization_id,
        )
        .order_by(Conversation.updated_at.desc())
        .all()
    )
