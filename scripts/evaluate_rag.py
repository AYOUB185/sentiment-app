#!/usr/bin/env python
"""Evaluate RAG answers against a JSONL set of expected keywords."""
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = ROOT / "data" / "rag_eval.jsonl"
API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000").rstrip("/")


def main() -> int:
    dataset = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATASET
    rows = [
        json.loads(line)
        for line in dataset.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not rows:
        raise SystemExit(f"No evaluation questions found in {dataset}")

    keyword_matches = 0
    keyword_total = 0
    verified_citations = 0
    try:
        for row in rows:
            request = Request(
                f"{API_URL}/rag/ask",
                data=json.dumps({"question": row["question"]}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urlopen(request, timeout=180) as response:
                result = json.load(response)
            answer = result["answer"].casefold()
            keywords = [str(word).casefold() for word in row.get("expected_keywords", [])]
            keyword_total += len(keywords)
            keyword_matches += sum(word in answer for word in keywords)
            verified_citations += bool(result.get("citations_verified") and result.get("citations"))
    except (HTTPError, URLError, KeyError, ValueError) as error:
        raise SystemExit(f"RAG evaluation failed: {error}") from error

    report = {
        "questions": len(rows),
        "expected_keyword_recall": round(keyword_matches / keyword_total, 4)
        if keyword_total else None,
        "verified_citation_rate": round(verified_citations / len(rows), 4),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
