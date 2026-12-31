"""
Adapter connecting:
Week 2 Taxonomy Normalizer
        +
Week 3 Hybrid Matcher
        +
FastAPI Application
"""

from typing import Any

from matcher.taxonomy.normalizer import extract_skills

from matcher.ranking.hybrid_matcher import (
    load_config,
    match_candidate_to_job,
)


def canonicalize_job_skills(skills: list[str]) -> list[str]:
    """
    Convert job skill aliases into canonical taxonomy names.

    Skills not found in the taxonomy are retained in normalized
    lowercase form instead of being discarded.
    """

    canonical_skills = []

    for skill in skills:
        extracted = extract_skills(skill)

        if extracted["canonical_skills"]:
            canonical_skills.extend(
                extracted["canonical_skills"]
            )
        else:
            normalized = " ".join(
                skill.strip().lower().split()
            )

            if normalized:
                canonical_skills.append(normalized)

    return list(dict.fromkeys(canonical_skills))


class MatchingEngine:
    """Connect taxonomy normalization with hybrid matching."""

    def __init__(self):
        # Validate the matching configuration at startup.
        self.config = load_config()

        self.model_version = "hybrid-v1.0"

    def match(
        self,
        candidate_resume: str,
        candidate_years_exp: float,
        job_title: str,
        required_skills: list[str],
        preferred_skills: list[str],
        required_experience: float = 0.0,
    ) -> dict[str, Any]:

        # 1. Extract canonical skills from candidate resume.
        candidate_result = extract_skills(candidate_resume)

        candidate_skills = candidate_result["canonical_skills"]

        # 2. Normalize job skill requirements.
        canonical_required = canonicalize_job_skills(
            required_skills
        )

        canonical_preferred = canonicalize_job_skills(
            preferred_skills
        )

        # 3. Prepare candidate data.
        candidate = {
            "skills": candidate_skills,
            "resume_text": candidate_resume,
            "years_experience": candidate_years_exp,
        }

        # 4. Prepare job data.
        job_description = " ".join([
            job_title,
            "Required skills:",
            " ".join(canonical_required),
            "Preferred skills:",
            " ".join(canonical_preferred),
        ])

        job = {
            "title": job_title,
            "required_skills": canonical_required,
            "preferred_skills": canonical_preferred,
            "description": job_description,
            "required_experience": required_experience,
        }

        # 5. Execute existing Week 3 hybrid matcher.
        result = match_candidate_to_job(candidate, job)

        return result


def load_matcher() -> MatchingEngine:
    """Initialize the matching engine during application startup."""
    return MatchingEngine()
