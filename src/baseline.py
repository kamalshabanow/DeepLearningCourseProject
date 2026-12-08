"""Baseline: same model as the agent (llm.MODEL), one simple prompt, no tools, no loop.

CLI (from the project root):  python src/baseline.py "question"
"""


def run(question: str) -> dict:
    """Ask the model once: "Answer the question about <llm.DATASET_DESCRIPTION>."

    Returns:
        {"answer": str}  # contains llm.NO_ANSWER when the model does not know
    """
    raise NotImplementedError
