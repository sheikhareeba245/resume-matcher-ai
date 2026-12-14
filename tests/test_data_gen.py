
import json
from datetime import datetime
from pathlib import Path

from matcher.data_gen import generate_dataset


def test_dataset_counts(tmp_path):
    result = generate_dataset(
        output_dir=tmp_path / "dataset",
        seed=42
    )

    assert len(result["candidates"]) == 300
    assert len(result["jobs"]) == 60
    assert len(result["applications"]) == 1200


def test_same_seed_generates_identical_bytes(tmp_path):
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"

    generate_dataset(first_dir, seed=42)
    generate_dataset(second_dir, seed=42)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl"
    ]

    for filename in filenames:
        first_bytes = (first_dir / filename).read_bytes()
        second_bytes = (second_dir / filename).read_bytes()

        assert first_bytes == second_bytes


def test_application_pairs_are_unique(tmp_path):
    result = generate_dataset(
        output_dir=tmp_path / "dataset",
        seed=42
    )

    pairs = [
        (a["candidate_id"], a["job_id"])
        for a in result["applications"]
    ]

    assert len(pairs) == len(set(pairs))


def test_shortlisted_values_are_binary(tmp_path):
    result = generate_dataset(
        output_dir=tmp_path / "dataset",
        seed=42
    )

    for application in result["applications"]:
        assert application["shortlisted"] in (0, 1)


def test_applications_span_six_months(tmp_path):
    result = generate_dataset(
        output_dir=tmp_path / "dataset",
        seed=42
    )

    months = {
        datetime.fromisoformat(
            a["applied_at"].replace("Z", "+00:00")
        ).month
        for a in result["applications"]
    }

    assert months == {1, 2, 3, 4, 5, 6}


def test_application_is_after_job_creation(tmp_path):
    result = generate_dataset(
        output_dir=tmp_path / "dataset",
        seed=42
    )

    jobs = {
        j["job_id"]: datetime.fromisoformat(
            j["created_at"].replace("Z", "+00:00")
        )
        for j in result["jobs"]
    }

    for application in result["applications"]:
        applied = datetime.fromisoformat(
            application["applied_at"].replace("Z", "+00:00")
        )

        assert applied >= jobs[application["job_id"]]


def test_jsonl_files_contain_valid_json(tmp_path):
    output_dir = tmp_path / "dataset"

    generate_dataset(output_dir, seed=42)

    for filename in [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl"
    ]:
        path = output_dir / filename

        with path.open(encoding="utf-8") as file:
            for line in file:
                record = json.loads(line)
                assert isinstance(record, dict)
