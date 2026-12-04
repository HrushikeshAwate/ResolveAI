from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.conversation import (
    ConversationCreate,
    ConversationDocumentsUpdate,
    ConversationResponse,
)
from app.services.conversation_service import (
    create_conversation,
    get_user_conversations,
    update_conversation_documents,
)
from app.services.message_service import get_user_conversation


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation_endpoint(
    conversation_data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_conversation(
        db=db,
        current_user=current_user,
        title=conversation_data.title,
        document_ids=conversation_data.document_ids,
    )


@router.put("/{conversation_id}/documents", response_model=ConversationResponse)
def update_conversation_documents_endpoint(
    conversation_id: int,
    payload: ConversationDocumentsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = get_user_conversation(db, conversation_id, current_user)
    return update_conversation_documents(
        db=db,
        conversation=conversation,
        current_user=current_user,
        document_ids=payload.document_ids,
    )


@router.get(
    "",
    response_model=list[ConversationResponse],
)
def list_conversations_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_user_conversations(
        db=db,
        current_user=current_user,
    )
