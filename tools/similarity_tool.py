"""Text similarity utility."""


def calculate_similarity(left: str, right: str) -> float:
    """Calculate placeholder similarity between two texts."""
    if not left or not right:
        return 0.0
    return 1.0 if left == right else 0.0

