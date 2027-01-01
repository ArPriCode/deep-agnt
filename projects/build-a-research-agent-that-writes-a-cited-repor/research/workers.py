def parse_findings(text, allowed):
    findings = []
    for line in parse_lines(text):
        parts = line.split("|")
        if len(parts) != 3:
            continue

        claim = parts[0].strip()
        source_id = parts[1].strip().upper()
        if source_id.startswith("NOTE"):
            source_id = source_id[4:].strip()

        quote = parts[2].strip().strip('"\'')

        if source_id in allowed and claim and quote:
            findings.append({
                "claim": claim,
                "source_id": source_id,
                "quote": quote,
            })

    return findings


def worker_prompt(subquestion, hits, docs):
    by_id = {doc["id"]: doc for doc in docs}
    blocks = []
    for hit in hits:
        doc_id = hit["id"] if isinstance(hit, dict) else hit
        if doc_id not in by_id:
            continue
        doc = by_id[doc_id]
        blocks.append(f"NOTE {doc['id']}: {doc['title']}\n{doc['text']}")
    notes = "\n\n".join(blocks)
    return (
        f"Sub-question: {subquestion}\n\n"
        f"{notes}\n\n"
        "Use only these notes. Answer with one finding per line as "
        'claim | SOURCE_ID | "exact quote copied from the note", '
        "up to four lines, nothing else."
    )


def research(subquestion, docs, model, k=4):
    hits = search(docs, subquestion, k)
    if not hits:
        return []
    prompt = worker_prompt(subquestion, hits, docs)
    reply = model.chat([{"role": "user", "content": prompt}])
    allowed_ids = {hit["id"] for hit in hits}
    return parse_findings(reply_text(reply), allowed_ids)


from concurrent.futures import ThreadPoolExecutor


def research_all(subquestions, docs, model, budget=4, workers=3):
    selected = list(subquestions)[:budget]

    def run_one(subquestion):
        try:
            findings = research(subquestion, docs, model)
            return findings if findings else []
        except Exception:
            return []

    if workers > 1:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            results = list(executor.map(run_one, selected))
        return dict(zip(selected, results))

    return {q: run_one(q) for q in selected}


def merge_findings(by_subquestion):
    seen = set()
    merged = []
    for findings in by_subquestion.values():
        for finding in findings:
            norm_quote = " ".join(finding["quote"].split()).lower()
            key = (finding["source_id"], norm_quote)
            if key not in seen:
                seen.add(key)
                merged.append(finding)
    return merged
