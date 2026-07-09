# rag/conversation.py
from datetime import datetime

class ConversationHistory:
    def __init__(self, max_turns: int = 10):
        self.history   = []
        self.max_turns = max_turns

    def add_user(self, message: str):
        self.history.append({
            "role":      "user",
            "content":   message,
            "timestamp": datetime.now().isoformat()
        })
        self._trim()

    def add_assistant(self, message: str, sources: list = None):
        self.history.append({
            "role":      "assistant",
            "content":   message,
            "sources":   sources or [],
            "timestamp": datetime.now().isoformat()
        })
        self._trim()

    def get_messages(self) -> list:
        return [
            {"role": h["role"], "content": h["content"]}
            for h in self.history
        ]

    def get_last_n(self, n: int) -> list:
        return self.get_messages()[-n:]

    def clear(self):
        self.history = []

    def _trim(self):
        max_msgs = self.max_turns * 2
        if len(self.history) > max_msgs:
            self.history = self.history[-max_msgs:]