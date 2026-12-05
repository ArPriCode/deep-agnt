import re


def judge(llm, question, answer):
  prompt = (
      "Score the following answer against the question using a scale from 1 to"
      " 5:\n1: Useless, completely wrong, or irrelevant\n2: Poor, mostly"
      " incorrect or missing key information\n3: Acceptable, partially correct"
      " but incomplete\n4: Good, accurate and helpful with minor room for"
      " improvement\n5: Excellent, completely accurate, clear, and"
      f" thorough\n\nQuestion: {question}\nAnswer: {answer}\n\nReply with a"
      " single integer score from 1 to 5."
  )

  for method in ("generate", "complete", "ask", "invoke", "chat"):
    if hasattr(llm, method):
      response = getattr(llm, method)(prompt)
      break
  else:
    response = llm(prompt)

  text = getattr(response, "text", None) or getattr(response, "content", None) or str(response)

  match = re.search(r"-?\d+", text)
  if not match:
    return 1

  score = int(match.group())
  return max(1, min(5, score))
