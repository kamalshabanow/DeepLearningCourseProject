"""Baseline: same model as the agent (llm.MODEL), one simple prompt, no tools, no loop.

CLI (from the project root):  python src/baseline.py "question"
"""
import sys

import llm

# The last two sentences match the agent's answer style, so the shared grader is fair to both.
PROMPT = (
    f"Answer the question about {llm.DATASET_DESCRIPTION}. "
    "Answer short, with the number or fact first. "
    f"If you do not know, say exactly: {llm.NO_ANSWER}"
)


def run(question: str) -> dict:
    """Ask the model once, without tools.

    Returns:
        {"answer": str}  # contains llm.NO_ANSWER when the model does not know
    """
    reply = llm.client.chat.completions.create(
        model=llm.MODEL,
        temperature=llm.TEMPERATURE,
        messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": question}],
    )
    return {"answer": reply.choices[0].message.content or ""}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit('usage: python src/baseline.py "question"')
    print(run(" ".join(sys.argv[1:]))["answer"])
