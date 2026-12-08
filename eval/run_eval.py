"""Run one mode on eval/data/eval.jsonl and save eval/results/<mode>.jsonl.

CLI:  python eval/run_eval.py --mode baseline|system|no_retry [--limit N]
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import agent  # noqa: E402
import baseline  # noqa: E402
import llm  # noqa: E402

EVAL_FILE = ROOT / "eval" / "data" / "eval.jsonl"
RESULTS = ROOT / "eval" / "results"

MODES = {
    "baseline": lambda q: baseline.run(q),
    "system": lambda q: agent.run(q),
    "no_retry": lambda q: agent.run(q, retry=False),
}

# First number in the answer, e.g. "12", "1,234,567", "1 234 567", "12.5".
NUMBER = re.compile(r"-?\d+(?:[ ,  ]\d{3})*(?:\.\d+)?")
# Phrases that mean "the data has no answer" (lowercase).
NO_ANSWER_PHRASES = [llm.NO_ANSWER.lower(), "i could not find the answer", "does not contain",
                     "not in the data", "no data", "don't know", "do not know", "not available"]


def grade(answer: str, gold: str, qtype: str) -> int:
    """Return 1 if `answer` is correct for `gold`, else 0. Small on purpose: easy to swap."""
    if gold == "TODO":
        return 0
    text = (answer or "").split("SQL:")[0].lower()  # ignore the SQL the agent adds at the end
    if qtype == "number":
        m = NUMBER.search(text)
        if not m:
            return 0
        x = float(re.sub(r"[^\d.-]", "", m.group()))
        g = float(gold.replace(",", ""))
        return int(abs(x - g) <= 0.01 * abs(g))  # within 1% (exact match when gold is 0)
    if qtype == "text":
        return int(gold.lower() in text)
    return int(any(p in text for p in NO_ANSWER_PHRASES))  # not_in_data


def bootstrap_ci(values: list, n: int = 1000) -> tuple:
    """95% percentile bootstrap interval of the mean of `values` (fixed seed)."""
    if not values:
        return 0.0, 0.0
    rng = random.Random(42)
    means = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Run one mode on the eval set.")
    parser.add_argument("--mode", required=True, choices=MODES)
    parser.add_argument("--limit", type=int, help="only the first N questions")
    args = parser.parse_args()

    lines = EVAL_FILE.read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines if line.strip()][: args.limit]
    todo = sum(r["gold"] == "TODO" for r in rows)
    if todo:
        print(f"WARNING: {todo} of {len(rows)} gold answers are still TODO (graded as wrong).")

    results = []
    for r in rows:
        try:
            answer = MODES[args.mode](r["question"])["answer"]
        except Exception as e:  # one broken question must not stop the run
            answer = f"ERROR: {e!r}"
        correct = grade(answer, r["gold"], r["type"])
        results.append({"id": r["id"], "answer": answer, "correct": correct})
        short = " ".join(answer.split())[:90]
        print(f"[{r['id']}] {'RIGHT' if correct else 'WRONG'} gold={r['gold']} | {short}")

    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / f"{args.mode}.jsonl"
    out.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in results), encoding="utf-8")

    scores = [x["correct"] for x in results]
    acc = sum(scores) / max(len(scores), 1)
    lo, hi = bootstrap_ci(scores)
    print(f"{args.mode}: accuracy {acc:.2f} (95% CI {lo:.2f}-{hi:.2f}), n={len(scores)}, saved {out}")


if __name__ == "__main__":
    main()
