class ChatMemory:
    def __init__(self, max_history=10):
        self.max_history = max_history
        self.history = []

    def save(self, question, answer):
        self.history.append({
            "question": question,
            "answer": answer
        })

        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get(self):
        if not self.history:
            return {}

        return self.history[-1]

memory = ChatMemory()