
import json
import re
from pathlib import Path
from functools import lru_cache


# Locate taxonomy.json from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[3]
TAXONOMY_PATH = PROJECT_ROOT / "data" / "taxonomy.json"


@lru_cache(maxsize=1)
def load_taxonomy():
    """Load canonical skills and their aliases from JSON."""

    with open(TAXONOMY_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


@lru_cache(maxsize=1)
def compile_patterns():
    """Compile safe regex patterns for all skill aliases."""

    taxonomy = load_taxonomy()
    patterns = []

    for canonical, aliases in taxonomy.items():
        for alias in aliases:

            # Escape regex characters such as +, # and .
            escaped_parts = [
                re.escape(part)
                for part in alias.split()
            ]

            # Allow flexible whitespace between words
            alias_pattern = r"\s+".join(escaped_parts)

            # Prevent partial-word matches
            pattern = (
                r"(?<![A-Za-z0-9_+#.])"
                + alias_pattern
                + r"(?![A-Za-z0-9_+#.])"
            )

            patterns.append(
                (
                    canonical,
                    alias,
                    re.compile(pattern, re.IGNORECASE)
                )
            )

    # Check longer aliases first to avoid shorter overlapping matches
    patterns.sort(key=lambda item: len(item[1]), reverse=True)

    return patterns


def extract_skills(text: str) -> dict:
    """
    Extract canonical skills and matched raw aliases.

    Returns:
        {
            "canonical_skills": [...],
            "matched_aliases": [...]
        }
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        return {
            "canonical_skills": [],
            "matched_aliases": []
        }

    candidates = []

    # Find every alias occurrence
    for canonical, alias, pattern in compile_patterns():
        for match in pattern.finditer(text):
            candidates.append(
                (
                    match.start(),
                    match.end(),
                    canonical,
                    match.group(0)
                )
            )

    # Earlier matches first; longer matches win when spans overlap
    candidates.sort(
        key=lambda item: (item[0], -(item[1] - item[0]))
    )

    selected = []
    last_end = -1

    for start, end, canonical, raw_alias in candidates:

        # Ignore overlapping matches
        if start < last_end:
            continue

        selected.append((start, canonical, raw_alias))
        last_end = end

    # Unique canonical skills, alphabetically sorted
    canonical_skills = sorted(
        {canonical for _, canonical, _ in selected}
    )

    # Preserve original alias spelling and text order
    matched_aliases = [
        raw_alias
        for _, _, raw_alias in selected
    ]

    return {
        "canonical_skills": canonical_skills,
        "matched_aliases": matched_aliases
    }
