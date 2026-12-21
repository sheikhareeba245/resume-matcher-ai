
from matcher.ranking.hybrid_matcher import (
    match_candidate_to_job,
    load_config
)


def sample_candidate():
    return {
        "skills": ["python", "sql", "pandas"],
        "resume_text": "Python SQL Pandas data analysis",
        "experience_years": 2
    }


def sample_job():
    return {
        "mandatory_skills": ["python", "sql", "docker", "aws"],
        "preferred_skills": ["pandas", "power bi"],
        "description": "Python SQL Docker AWS data engineering",
        "required_experience": 3
    }


def test_cap_below_50_percent():
    candidate = sample_candidate()
    job = sample_job()
    job["mandatory_skills"].append("java")

    result = match_candidate_to_job(candidate, job)

    assert result["score_cap_applied"] is True
    assert result["score"] <= 55.0


def test_exactly_50_percent_no_cap():
    result = match_candidate_to_job(
        sample_candidate(), sample_job()
    )

    assert result["score_cap_applied"] is False


def test_component_score_bounds():
    result = match_candidate_to_job(
        sample_candidate(), sample_job()
    )

    for score in result["component_scores"].values():
        assert 0 <= score <= 100


def test_final_score_bounds():
    result = match_candidate_to_job(
        sample_candidate(), sample_job()
    )

    assert 0 <= result["score"] <= 100


def test_matched_and_missing_skills():
    result = match_candidate_to_job(
        sample_candidate(), sample_job()
    )

    assert result["matched_required"] == ["python", "sql"]
    assert result["missing_required"] == ["aws", "docker"]


def test_deterministic_output():
    candidate = sample_candidate()
    job = sample_job()

    first = match_candidate_to_job(candidate, job)
    second = match_candidate_to_job(candidate, job)

    assert first == second


def test_config_weights():
    config = load_config()

    assert abs(sum(config["weights"].values()) - 1.0) < 1e-9
