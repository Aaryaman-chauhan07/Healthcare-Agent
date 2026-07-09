# rag/rag_engine.py
import os
from groq import Groq
from dotenv import load_dotenv

from .retriever      import smart_retrieve
from .prompt_builder import build_prompt
from .conversation   import ConversationHistory

load_dotenv()

class RAGEngine:
    def __init__(self, model: str = "llama-3.1-8b-instant"):
        self.client  = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model   = model
        self.history = ConversationHistory(max_turns=10)

    def query(self, user_question: str, top_k: int = 3) -> dict:
        # Step 1: Retrieve from ChromaDB
        retrieval = smart_retrieve(user_question, top_k=top_k)
        context   = retrieval.get("context", "")
        sources   = retrieval.get("sources", [])

        # Step 2: Build prompt
        messages = build_prompt(
            user_query           = user_question,
            context              = context,
            sources              = sources,
            conversation_history = self.history.get_messages()
        )

        # Step 3: Call Groq LLM
        response = self.client.chat.completions.create(
            model       = self.model,
            messages    = messages,
            temperature = 0.3,
            max_tokens  = 1024
        )

        answer = response.choices[0].message.content

        # Step 4: Save to history
        self.history.add_user(user_question)
        self.history.add_assistant(answer, sources=sources)

        return {
            "question":        user_question,
            "answer":          answer,
            "sources":         sources,
            "context_found":   retrieval.get("found", False),
            "scores":          retrieval.get("scores", [])
        }

    def clear_history(self):
        self.history.clear()

    def get_history(self) -> list:
        return self.history.get_messages()