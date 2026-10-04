from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.user import User


def create_conversation(
    db: Session,
    current_user: User,
    title: str | None = None,
) -> Conversation:
    conversation = Conversation(
        user_id=current_user.id,
        organization_id=current_user.organization_id,
        title=title,
    )

    db.add(conversation)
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
