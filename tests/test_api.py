import pytest

from fastapi.testclient import TestClient

from matcher.api import main


class FakeMatcher:
    """Controlled matcher for API contract tests."""

    model_version = "hybrid-v1.0"

    def match(self, **kwargs):
        return {
            "score": 76.4,
            "matched_required": [
                "fastapi",
                "python",
                "sql",
            ],
            "missing_required": [
                "docker",
            ],
            "model_version": self.model_version,
        }


@pytest.fixture
def client(monkeypatch):
    """
    Replace the real matcher before application startup.

    This prevents FastAPI lifespan from replacing our fake
    matcher with the actual matching engine.
    """

    monkeypatch.setattr(
        main,
        "load_matcher",
        lambda: FakeMatcher(),
    )

    with TestClient(main.app) as test_client:
        yield test_client


def valid_payload():
    return {
        "candidate_resume": "Python SQL FastAPI Git",
        "candidate_years_exp": 1.5,
        "job_title": "Junior AI Engineer",
        "required_skills": [
            "python",
            "fastapi",
            "sql",
            "docker",
        ],
        "preferred_skills": [
            "pytest",
            "redis",
        ],
    }


def test_health_endpoint(client):
    response = client.get("/healthz")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["model_version"] == "hybrid-v1.0"


def test_valid_match(client):
    response = client.post(
        "/api/v1/match",
        json=valid_payload(),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["score"] == 76.4
    assert "python" in data["matched_required"]
    assert "docker" in data["missing_required"]
    assert data["request_id"].startswith("req_")
    assert data["latency_ms"] >= 0
    assert data["model_version"] == "hybrid-v1.0"


def test_negative_experience_rejected(client):
    payload = valid_payload()
    payload["candidate_years_exp"] = -1

    response = client.post(
        "/api/v1/match",
        json=payload,
    )

    assert response.status_code == 422


def test_more_than_100_skills_rejected(client):
    payload = valid_payload()
    payload["required_skills"] = [
        f"skill{i}" for i in range(101)
    ]
    payload["preferred_skills"] = []

    response = client.post(
        "/api/v1/match",
        json=payload,
    )

    assert response.status_code == 422


def test_oversized_resume_rejected(client):
    payload = valid_payload()
    payload["candidate_resume"] = "A" * (50 * 1024 + 1)

    response = client.post(
        "/api/v1/match",
        json=payload,
    )

    assert response.status_code == 422


def test_empty_resume_rejected(client):
    payload = valid_payload()
    payload["candidate_resume"] = ""

    response = client.post(
        "/api/v1/match",
        json=payload,
    )

    assert response.status_code == 422
