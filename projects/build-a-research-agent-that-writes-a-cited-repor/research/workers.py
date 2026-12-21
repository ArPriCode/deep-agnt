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
