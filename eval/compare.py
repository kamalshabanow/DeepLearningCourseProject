"""Paired comparison of two result files with a bootstrap interval.

CLI:  python eval/compare.py baseline system
"""
import json
import sys

from run_eval import RESULTS, bootstrap_ci


def load(mode: str) -> dict:
    """Return {id: correct} from eval/results/<mode>.jsonl."""
    lines = (RESULTS / f"{mode}.jsonl").read_text(encoding="utf-8").splitlines()
    return {r["id"]: r["correct"] for r in map(json.loads, filter(str.strip, lines))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3:
        sys.exit("usage: python eval/compare.py A B   (e.g. baseline system)")
    name_a, name_b = sys.argv[1], sys.argv[2]
    a, b = load(name_a), load(name_b)
    ids = sorted(a.keys() & b.keys())  # pair by id: only questions answered by both
    if not ids:
        sys.exit("No common ids in the two result files.")
    xa, xb = [a[i] for i in ids], [b[i] for i in ids]
    fixed = sum(x == 0 and y == 1 for x, y in zip(xa, xb))
    broken = sum(x == 1 and y == 0 for x, y in zip(xa, xb))
    # Mean of the paired differences = acc(B) - acc(A); resampling them resamples the paired ids.
    diff = [y - x for x, y in zip(xa, xb)]

    print(f"Paired on {len(ids)} ids (A = {name_a}, B = {name_b}).\n")
    print("| Mode | Accuracy | 95% CI |\n|---|---|---|")
    for name, xs in [(name_a, xa), (name_b, xb)]:
        lo, hi = bootstrap_ci(xs)
        print(f"| {name} | {sum(xs) / len(xs):.2f} | [{lo:.2f}, {hi:.2f}] |")
    lo, hi = bootstrap_ci(diff)
    print("\n| Paired | Value |\n|---|---|")
    print(f"| Fixed ({name_a} wrong, {name_b} right) | {fixed} |")
    print(f"| Broken ({name_a} right, {name_b} wrong) | {broken} |")
    print(f"| Difference {name_b} - {name_a} | {sum(diff) / len(diff):+.2f}, 95% CI [{lo:+.2f}, {hi:+.2f}] |")


if __name__ == "__main__":
    main()
