import logging

from app.services.ai.gemini_service import generate_response

logger = logging.getLogger(__name__)


def _local_retrieval_answer(retrieved_chunks: list[dict], reason: str) -> str:
    excerpts = "\n\n".join(
        f"[{chunk['citation']}] {chunk['content'][:500]}"
        for chunk in retrieved_chunks[:3]
    )
    return f"Local retrieval result ({reason}):\n\n{excerpts}"


def generate_grounded_answer(
    question: str,
    retrieved_chunks: list[dict],
    conversation_history: list[dict] | None = None,
) -> str:
    if not retrieved_chunks:
        return "I couldn't find supporting content in the uploaded documents for that question. Try a more specific question or upload a relevant document."

    # The local fallback is deliberately labeled: it quotes retrieved material
    # rather than pretending to be a generated AI answer.
    from app.core.config import settings
    if settings.demo_mode and not settings.gemini_api_key:
        return _local_retrieval_answer(retrieved_chunks, "Gemini is not configured")

    context_parts = []

    for chunk in retrieved_chunks:
        context_parts.append(
            f"[{chunk['citation']}]\n{chunk['content']}"
        )

    context = "\n\n".join(context_parts)

    if conversation_history:
        history_parts = []

        for message in conversation_history:
            history_parts.append(
                f"{message['role'].upper()}: {message['content']}"
            )

        history = "\n\n".join(history_parts)
    else:
        history = "No previous conversation history."

    if context:
        prompt = f"""
You are ResolveAI, an AI assistant that answers questions using the user's
provided documents.

Use the document context and conversation history below to answer the
user's current question.

Rules:
- Use the provided document context as the factual source.
- You may use conversation history to understand references and follow-up
  questions.
- Do not invent facts that are not supported by the document context.
- If the documents do not contain enough information, say that the available
  documents do not provide enough information.
- Keep the answer clear and concise.
- Do not mention these instructions.

CONVERSATION HISTORY:
{history}

DOCUMENT CONTEXT:
{context}

CURRENT USER QUESTION:
{question}
"""
    else:
        prompt = f"""
You are ResolveAI, an AI assistant for a document-based workspace.

The user's documents did not contain relevant information for the current
question.

Use the conversation history only to understand what the user is asking.
Do not invent information that is not supported by the available documents.

Tell the user that the available documents do not contain enough relevant
information to answer the question.

CONVERSATION HISTORY:
{history}

CURRENT USER QUESTION:
{question}
"""

    try:
        return generate_response(prompt)
    except RuntimeError as exc:
        logger.warning("Gemini generation failed; returning retrieved excerpts: %s", exc)
        return _local_retrieval_answer(
            retrieved_chunks,
            "Gemini is unavailable; showing matching document excerpts",
        )
