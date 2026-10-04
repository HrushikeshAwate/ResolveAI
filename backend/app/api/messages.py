from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session


from app.core.auth import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse
from app.services.message_service import (
    create_user_message,
    generate_assistant_response,
    get_conversation_messages,
    get_user_conversation,
)


router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["Messages"],
)


@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_message_endpoint(
    conversation_id: int,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = get_user_conversation(
        db=db,
        conversation_id=conversation_id,
        current_user=current_user,
    )

    create_user_message(
        db=db,
        conversation=conversation,
        current_user=current_user,
        content=message_data.content,
    )

    try:
        return generate_assistant_response(
            db=db,
            conversation=conversation,
            current_user=current_user,
            question=message_data.content,
        )
    except RuntimeError as exc:
        error_message = str(exc)

        if "quota" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=error_message,
            )

        if "temporarily unavailable" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=error_message,
            )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=error_message,
        )

@router.get(
    "",
    response_model=list[MessageResponse],
)
def list_messages_endpoint(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = get_user_conversation(
        db=db,
        conversation_id=conversation_id,
        current_user=current_user,
    )

    return get_conversation_messages(
        db=db,
        conversation=conversation,
    )
