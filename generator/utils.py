"""
Utility functions for question generation
"""
import random
from typing import List, Any


def shuffle_options(correct_answer: str, distractors: List[str]) -> tuple[List[str], int]:
    """
    Combine correct answer with distractors and shuffle

    Args:
        correct_answer: The correct answer
        distractors: List of incorrect answers

    Returns:
        Tuple of (shuffled_options, correct_index)
    """
    options = [correct_answer] + distractors
    random.shuffle(options)
    correct_index = options.index(correct_answer)

    return options, correct_index


def get_random_items(items: List[Any], count: int, exclude: Any = None) -> List[Any]:
    """
    Get random items from a list, optionally excluding one item

    Args:
        items: List to select from
        count: Number of items to select
        exclude: Item to exclude from selection

    Returns:
        List of randomly selected items
    """
    if exclude is not None:
        items = [item for item in items if item != exclude]

    if len(items) <= count:
        return items

    return random.sample(items, count)


def deduplicate_by_key(items: List[dict], key: str) -> List[dict]:
    """
    Remove duplicates from list of dictionaries based on a key

    Args:
        items: List of dictionaries
        key: Key to check for uniqueness

    Returns:
        List with duplicates removed
    """
    seen = set()
    unique_items = []

    for item in items:
        value = item.get(key)
        if value and value not in seen:
            seen.add(value)
            unique_items.append(item)

    return unique_items


def is_valid_question(question_dict: dict) -> bool:
    """
    Validate that a question has all required fields

    Args:
        question_dict: Question dictionary to validate

    Returns:
        True if valid, False otherwise
    """
    required_fields = ["question", "options", "correct_index", "category"]

    # Check all required fields exist
    for field in required_fields:
        if field not in question_dict:
            return False

    # Validate options
    options = question_dict.get("options", [])
    if not isinstance(options, list) or len(options) != 4:
        return False

    # Validate correct_index
    correct_index = question_dict.get("correct_index")
    if not isinstance(correct_index, int) or correct_index < 0 or correct_index >= 4:
        return False

    return True
