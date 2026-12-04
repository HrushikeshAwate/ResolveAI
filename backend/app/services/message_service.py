from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.services.ai.answer_service import generate_grounded_answer
from app.services.rag.retrieval import retrieve_for_documents


def get_user_conversation(
    db: Session,
    conversation_id: int,
    current_user: User,
) -> Conversation:
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id,
            Conversation.organization_id == current_user.organization_id,
        )
        .first()
    )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    return conversation


def create_user_message(
    db: Session,
    conversation: Conversation,
    current_user: User,
    content: str,
) -> Message:
    if not conversation.title or conversation.title == "New chat":
        conversation.title = content[:64]
    message = Message(
        conversation_id=conversation.id,
        user_id=current_user.id,
        organization_id=current_user.organization_id,
        role="user",
        content=content,
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def create_assistant_message(
    db: Session,
    conversation: Conversation,
    current_user: User,
    content: str,
    citations: list[dict],
) -> Message:
    message = Message(
        conversation_id=conversation.id,
        user_id=current_user.id,
        organization_id=current_user.organization_id,
        role="assistant",
        content=content,
        citations=citations,
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def generate_assistant_response(
    db: Session,
    conversation: Conversation,
    current_user: User,
    question: str,
) -> Message:
    previous_messages = get_conversation_messages(
        db=db,
        conversation=conversation,
    )

    conversation_history = [
        {
            "role": message.role,
            "content": message.content,
        }
        for message in previous_messages
    ]

    retrieved_chunks = retrieve_for_documents(
        query=question,
        organization_id=current_user.organization_id,
        document_ids=conversation.document_ids or [],
        n_results=5,
    )

    answer = generate_grounded_answer(
        question=question,
        retrieved_chunks=retrieved_chunks,
        conversation_history=conversation_history,
    )

    citations = [
        {
            "citation": chunk["citation"],
            "document_id": chunk["document_id"],
            "filename": chunk["filename"],
            "chunk_index": chunk["chunk_index"],
            "distance": chunk["distance"],
        }
        for chunk in retrieved_chunks
    ]

    return create_assistant_message(
        db=db,
        conversation=conversation,
        current_user=current_user,
        content=answer,
        citations=citations,
    )

def get_conversation_messages(
    db: Session,
    conversation: Conversation,
) -> list[Message]:
    return (
        db.query(Message)
        .filter(
            Message.conversation_id == conversation.id,
        )
        .order_by(Message.created_at.asc())
        .all()
    )
