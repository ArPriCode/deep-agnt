TOOLS = {
    "search": "Look up facts in the company knowledge base.",
    "calculate": "Do arithmetic and numeric conversions.",
    "weather": "Get the current weather for a city.",
}


def _call_llm(llm, prompt):
  """Call the LLM using whichever method agentkit.llm.LLM exposes."""
  for method_name in ("complete", "generate", "ask", "chat", "invoke", "reply"):
    method = getattr(llm, method_name, None)
    if callable(method):
      if method_name == "chat":
        try:
          return method([{"role": "user", "content": prompt}])
        except TypeError:
          return method(prompt)
      return method(prompt)
  if callable(llm):
    return llm(prompt)
  raise AttributeError(
      f"No supported call method found on LLM. Available attributes: {dir(llm)}"
  )


def route(llm, question):
  """Return the name of the tool that should answer this question."""
  if not question or not str(question).strip():
    return "search"

  tool_descriptions = "\n".join(
      f"- {name}: {desc}" for name, desc in TOOLS.items()
  )
  prompt = (
      "Choose the single best tool to answer the user's question.\n\n"
      f"Available tools:\n{tool_descriptions}\n\n"
      f"Question: {question}\n\n"
      "Reply with only the exact tool name (search, calculate, or weather)."
  )

  response = _call_llm(llm, prompt)
  text = str(response).lower().strip()

  # 1. Exact match after stripping common markdown/punctuation
  cleaned = text.strip(" \t\n\r.,!?;:'\"`*")
  if cleaned in TOOLS:
    return cleaned

  # 2. Substring fallback (e.g. "I would use the search tool" or "**search**")
  for name in TOOLS:
    if name in text:
      return name

  # 3. Guaranteed valid key fallback
  return "search"
