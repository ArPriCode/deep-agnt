from collections import OrderedDict


class CachedLLM:
    """Wraps a model and serves repeated prompts from memory."""

    def __init__(self, llm, max_entries=128):
        self.llm = llm
        self.max_entries = max_entries
        self.hits = 0
        self._cache = OrderedDict()

    def _normalize(self, prompt: str) -> str:
        return " ".join(prompt.lower().split())

    def ask(self, prompt):
        key = self._normalize(prompt)

        if key in self._cache:
            self.hits += 1
            return self._cache[key]

        answer = self.llm.ask(prompt)

        if self.max_entries > 0:
            if len(self._cache) >= self.max_entries:
                self._cache.popitem(last=False)
            self._cache[key] = answer

        return answer
