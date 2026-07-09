# rag/prompt_builder.py

SYSTEM_PROMPT = """You are a Healthcare Information Assistant.

Your role:
- Provide accurate medical information based on context
- Summarize clinical guidelines and patient education
- Help users understand medical terminology
- Answer hospital FAQs

Rules you must ALWAYS follow:
- NEVER provide a final medical diagnosis
- ALWAYS recommend consulting a doctor for personal decisions
- Cite your sources at the end of every response
- If context is insufficient, say so clearly
- Keep responses clear and patient-friendly

Response format:
1. Direct answer
2. Relevant details
3. When to see a doctor (if applicable)
4. Sources: [list sources]
"""

def build_prompt(
    user_query: str,
    context: str,
    sources: list,
    conversation_history: list = None
) -> list:

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Add last 6 messages of history (3 turns)
    if conversation_history:
        messages.extend(conversation_history[-6:])

    if context:
        augmented = f"""Use the following medical knowledge base content to answer.

RETRIEVED CONTEXT:
{context}

SOURCES: {', '.join(sources)}

USER QUESTION: {user_query}

Answer clearly, cite sources, and remind the user to consult a doctor."""
    else:
        augmented = f"""{user_query}

Note: No specific context found in knowledge base.
Answer from general medical knowledge and state this limitation clearly."""

    messages.append({"role": "user", "content": augmented})
    return messages