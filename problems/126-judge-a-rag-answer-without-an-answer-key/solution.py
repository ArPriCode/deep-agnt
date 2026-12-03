import string


def _is_yes(reply: str) -> bool:
  words = reply.strip().split()
  if not words:
    return False
  first = words[0].lower().strip(string.punctuation)
  return first == "yes"


def faithfulness(question, answer, contexts, split, judge):
  raw_claims = split(CLAIMS_PROMPT.format(question=question, answer=answer))
  claims = [line.strip() for line in raw_claims.splitlines() if line.strip()]
  if not claims:
    return None

  joined_context = "\n\n".join(contexts)
  yes_count = 0
  for claim in claims:
    verdict = judge(
        SUPPORT_PROMPT.format(context=joined_context, claim=claim)
    )
    if _is_yes(verdict):
      yes_count += 1

  return yes_count / len(claims)


def context_precision(question, answer, contexts, judge):
  useful_count = 0
  precisions = []
  for k, chunk in enumerate(contexts, start=1):
    verdict = judge(
        USEFUL_PROMPT.format(question=question, answer=answer, chunk=chunk)
    )
    if _is_yes(verdict):
      useful_count += 1
      precisions.append(useful_count / k)

  if not precisions:
    return 0.0
  return sum(precisions) / len(precisions)


def evaluate(rows, split, judge):
  results = []
  f_scores = []
  p_scores = []

  for row in rows:
    q = row["question"]
    a = row["answer"]
    c = row["contexts"]

    f = faithfulness(q, a, c, split, judge)
    p = context_precision(q, a, c, judge)

    results.append({"faithfulness": f, "context_precision": p})
    if f is not None:
      f_scores.append(f)
    if p is not None:
      p_scores.append(p)

  mean_f = sum(f_scores) / len(f_scores) if f_scores else None
  mean_p = sum(p_scores) / len(p_scores) if p_scores else None

  return {
      "rows": results,
      "faithfulness": mean_f,
      "context_precision": mean_p,
  }
