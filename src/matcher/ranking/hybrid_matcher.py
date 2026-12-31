import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_CONFIG = Path("src/matcher/ranking/config.json")


def load_config(config_path=None):
    path = Path(config_path) if config_path else DEFAULT_CONFIG

    with open(path, "r", encoding="utf-8") as file:
        config = json.load(file)

    weights = config["weights"]

    expected = {
        "mandatory",
        "preferred",
        "text_similarity",
        "experience"
    }

    if set(weights) != expected:
        raise ValueError("Invalid scoring weight keys")

    if any(not 0 <= value <= 1 for value in weights.values()):
        raise ValueError("Weights must be between 0 and 1")

    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise ValueError("Weights must add up to 1.0")

    if not 0 <= config["mandatory_skill_threshold"] <= 1:
        raise ValueError("Invalid mandatory skill threshold")

    if not 0 <= config["score_cap"] <= 100:
        raise ValueError("Invalid score cap")

    return config


def normalize_skills(skills):
    """Normalize skill strings for comparison."""

    return {
        str(skill).strip().lower()
        for skill in skills
        if str(skill).strip()
    }


def calculate_skill_coverage(candidate_skills, required_skills):
    candidate_set = normalize_skills(candidate_skills)
    required_set = normalize_skills(required_skills)

    if not required_set:
        return 1.0, [], []

    matched = sorted(candidate_set & required_set)
    missing = sorted(required_set - candidate_set)

    coverage = len(matched) / len(required_set)

    return coverage, matched, missing


def calculate_text_similarity(candidate_text, job_text):
    candidate_text = str(candidate_text or "").strip()
    job_text = str(job_text or "").strip()

    if not candidate_text or not job_text:
        return 0.0

    try:
        vectorizer = TfidfVectorizer(sublinear_tf=True)

        vectors = vectorizer.fit_transform([
            candidate_text,
            job_text
        ])

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return float(max(0.0, min(similarity, 1.0)))

    except ValueError:
        return 0.0


def calculate_experience_alignment(
    candidate_experience,
    required_experience
):
    candidate_experience = max(float(candidate_experience), 0.0)
    required_experience = max(float(required_experience), 0.0)

    if required_experience == 0:
        return 1.0

    return min(candidate_experience / required_experience, 1.0)


def match_candidate_to_job(candidate, job, config_path=None):
    config = load_config(config_path)
    weights = config["weights"]

    candidate_skills = candidate.get("skills", [])

    mandatory = job.get("mandatory_skills", [])
    preferred = job.get("preferred_skills", [])

    mandatory_coverage, matched, missing = (
        calculate_skill_coverage(candidate_skills, mandatory)
    )

    preferred_coverage, preferred_matched, preferred_missing = (
        calculate_skill_coverage(candidate_skills, preferred)
    )

    text_similarity = calculate_text_similarity(
        candidate.get("resume_text", ""),
        job.get("description", "")
    )

    experience_alignment = calculate_experience_alignment(
        candidate.get("experience_years", 0),
        job.get("required_experience", 0)
    )

    components = {
        "mandatory": mandatory_coverage,
        "preferred": preferred_coverage,
        "text_similarity": text_similarity,
        "experience": experience_alignment
    }

    breakdown = {
        name: round(value * weights[name] * 100, 2)
        for name, value in components.items()
    }

    final_score = sum(breakdown.values())

    cap_applied = (
        mandatory_coverage
        < config["mandatory_skill_threshold"]
    )

    if cap_applied:
        final_score = min(final_score, config["score_cap"])

    return {
        "score": round(final_score, 2),
        "matched_required": matched,
        "missing_required": missing,
        "matched_preferred": preferred_matched,
        "missing_preferred": preferred_missing,
        "score_breakdown": breakdown,
        "component_scores": {
            name: round(value * 100, 2)
            for name, value in components.items()
        },
        "score_cap_applied": cap_applied,
        "model_version": config["model_version"]
    }
