import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.ranking.hybrid_matcher import match_candidate_to_job

BENCHMARK_PATH = ROOT / "data" / "golden" / "golden_benchmark.jsonl"


def load_benchmark(path):
    with open(path, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def keyword_baseline(candidate, job):
    candidate_skills = {
        str(skill).strip().lower()
        for skill in candidate.get("skills", [])
    }
    mandatory_skills = {
        str(skill).strip().lower()
        for skill in job.get("mandatory_skills", [])
    }

    if not mandatory_skills:
        return 0.0

    return len(candidate_skills & mandatory_skills) / len(mandatory_skills)


def precision_at_5(items):
    top = items[:5]
    if not top:
        return 0.0

    relevant = sum(item["relevance"] >= 2 for item in top)
    return relevant / len(top)


def dcg_at_10(items):
    total = 0.0

    for position, item in enumerate(items[:10], start=1):
        relevance = item["relevance"]
        gain = (2 ** relevance) - 1
        total += gain / math.log2(position + 1)

    return total


def ndcg_at_10(items):
    actual = dcg_at_10(items)

    ideal = sorted(
        items,
        key=lambda item: item["relevance"],
        reverse=True
    )

    ideal_score = dcg_at_10(ideal)

    if ideal_score == 0:
        return 0.0

    return actual / ideal_score


def evaluate(records, score_field):
    groups = {}

    for record in records:
        candidate_id = record["candidate_id"]

        groups.setdefault(candidate_id, []).append({
            "job_id": str(record["job_id"]),
            "relevance": int(record["relevance"]),
            "score": record[score_field]
        })

    precision_values = []
    ndcg_values = []

    for items in groups.values():
        ranked = sorted(
            items,
            key=lambda item: (-item["score"], item["job_id"])
        )

        precision_values.append(precision_at_5(ranked))
        ndcg_values.append(ndcg_at_10(ranked))

    if not precision_values:
        raise ValueError("Benchmark contains no candidate groups")

    return (
        sum(precision_values) / len(precision_values),
        sum(ndcg_values) / len(ndcg_values)
    )


def main():
    if not BENCHMARK_PATH.exists():
        raise FileNotFoundError(
            f"Benchmark not found: {BENCHMARK_PATH}"
        )

    records = load_benchmark(BENCHMARK_PATH)

    if not records:
        raise ValueError("Benchmark file is empty")

    for record in records:
        for field in (
            "candidate_id",
            "job_id",
            "relevance",
            "candidate",
            "job"
        ):
            if field not in record:
                raise ValueError(f"Missing field: {field}")

        if int(record["relevance"]) not in (0, 1, 2, 3):
            raise ValueError("Relevance must be between 0 and 3")

        candidate = record["candidate"]
        job = record["job"]

        record["baseline_score"] = keyword_baseline(
            candidate, job
        )

        hybrid_result = match_candidate_to_job(candidate, job)

        record["hybrid_score"] = hybrid_result["score"]

    baseline_p5, baseline_ndcg = evaluate(records, "baseline_score")
    hybrid_p5, hybrid_ndcg = evaluate(records, "hybrid_score")

    print("\nGolden Benchmark Results")
    print("=" * 57)
    print(f"{'Model':<20}{'Precision@5':>17}{'NDCG@10':>15}")
    print("-" * 57)

    print(
        f"{'Baseline':<20}"
        f"{baseline_p5:>17.4f}"
        f"{baseline_ndcg:>15.4f}"
    )

    print(
        f"{'Hybrid':<20}"
        f"{hybrid_p5:>17.4f}"
        f"{hybrid_ndcg:>15.4f}"
    )

    print("-" * 57)
    print(f"Total benchmark pairs: {len(records)}")
    print(
        "Unique candidates:",
        len(set(record["candidate_id"] for record in records))
    )


if __name__ == "__main__":
    main()
