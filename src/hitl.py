"""Human-in-the-Loop helpers for notebook interaction.

Provides simple input()-based approval/rejection flow at agent checkpoints.
Max 3 retries per checkpoint before proceeding with best attempt.
"""

from typing import Any, Callable, TypeVar
from pydantic import BaseModel

T = TypeVar('T')

MAX_RETRIES = 3


def display_output(label: str, data: Any) -> None:
    """Display agent output clearly for user review."""
    print("=" * 60)
    print(f"  {label}")
    print("=" * 60)
    if isinstance(data, BaseModel):
        for field_name, value in data.model_dump().items():
            if isinstance(value, list):
                print(f"  {field_name}:")
                for item in value:
                    print(f"    - {item}")
            else:
                print(f"  {field_name}: {value}")
    elif isinstance(data, str):
        print(data)
    else:
        print(str(data))
    print("=" * 60)


def hitl_approve(
    label: str,
    output: T,
    regenerate_fn: Callable[[str], T],
) -> T:
    """HITL checkpoint: display output, get user approval or feedback.

    Args:
        label: What agent produced this output
        output: The agent's output to review
        regenerate_fn: Function that takes feedback string and returns new output

    Returns:
        The approved output (original or regenerated)
    """
    for attempt in range(MAX_RETRIES + 1):
        display_output(label, output)

        if attempt == MAX_RETRIES:
            print(f"\n  Max retries ({MAX_RETRIES}) reached. Proceeding with current output.")
            return output

        response = input("\n  Approve? (yes / no / type feedback): ").strip().lower()

        if response in ("yes", "y", ""):
            print("  ✓ Approved")
            return output
        else:
            feedback = response if response not in ("no", "n") else ""
            if not feedback:
                feedback = input("  Enter feedback for regeneration: ").strip()
            print(f"  ↻ Regenerating (attempt {attempt + 2}/{MAX_RETRIES + 1})...")
            output = regenerate_fn(feedback)

    return output
