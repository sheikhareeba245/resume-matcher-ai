
import argparse
import json
import random
from calendar import monthrange
from datetime import datetime, date, time, timedelta, timezone
from pathlib import Path


# Fixed six-month reference period
START_DATE = date(2026, 1, 1)
END_DATE = date(2026, 6, 30)

CANDIDATE_COUNT = 300
JOB_COUNT = 60
APPLICATION_COUNT = 1200

CITIES = [
    "Multan", "Lahore", "Karachi", "Islamabad",
    "Peshawar", "Faisalabad", "Rawalpindi", "Quetta"
]

# Canonical skill names and their real-world variations
SKILL_VARIANTS = {
    "Python": ["Python", "python ", "PYTHON"],
    "SQL": ["SQL", "sql ", "Sql"],
    "Java": ["Java", "JAVA", "java "],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "nodejs "],
    "React": ["React", "react ", "REACT"],
    "Pandas": ["Pandas", "pandas ", "PANDAS"],
    "NumPy": ["NumPy", "numpy", "NUMPY"],
    "Machine Learning": [
        "Machine Learning", "machine learning", "ML"
    ],
    "Power BI": ["Power BI", "power bi ", "PowerBI"],
    "Excel": ["Excel", "excel ", "EXCEL"],
    "FastAPI": ["FastAPI", "fastapi ", "FASTAPI"],
    "Git": ["Git", "git ", "GIT"],
    "Docker": ["Docker", "docker ", "DOCKER"],
    "TensorFlow": ["TensorFlow", "tensorflow", "TF"],
    "AWS": ["AWS", "aws ", "Amazon Web Services"]
}

SKILLS = list(SKILL_VARIANTS.keys())

JOB_TITLES = [
    "Data Analyst",
    "Junior Python Developer",
    "Machine Learning Engineer",
    "Data Scientist",
    "Backend Developer",
    "Frontend Developer",
    "AI Engineer",
    "Business Intelligence Analyst",
    "Software Engineer",
    "Data Engineer"
]


def random_datetime(rng, start, end):
    """Generate a deterministic UTC datetime within a range."""
    start_seconds = int(start.timestamp())
    end_seconds = int(end.timestamp())

    timestamp = rng.randint(start_seconds, end_seconds)

    return datetime.fromtimestamp(timestamp, tz=timezone.utc)


def normalize_skill(skill):
    """Map messy skill names to canonical names."""
    cleaned = skill.strip().lower()

    for canonical, variants in SKILL_VARIANTS.items():
        if cleaned in {v.strip().lower() for v in variants}:
            return canonical

    return cleaned


def generate_candidates(rng):
    candidates = []

    for i in range(1, CANDIDATE_COUNT + 1):

        # Include fresh graduates and experienced candidates.
        years_exp = rng.choices(
            [0, 1, 2, 3, 4, 5, 6, 7, 8],
            weights=[30, 15, 12, 10, 8, 7, 6, 5, 7]
        )[0]

        # Some profiles intentionally have very few skills.
        skill_count = rng.choices(
            [0, 1, 2, 3, 4, 5, 6, 7, 8],
            weights=[5, 8, 12, 15, 18, 15, 12, 8, 7]
        )[0]

        selected = rng.sample(
            SKILLS,
            min(skill_count, len(SKILLS))
        )

        raw_skills = [
            rng.choice(SKILL_VARIANTS[skill])
            for skill in selected
        ]

        experience_text = (
            "Fresh graduate seeking an entry-level opportunity."
            if years_exp == 0
            else f"Professional with {years_exp} years of experience."
        )

        resume_text = (
            f"{experience_text} "
            f"Technical skills: {', '.join(raw_skills) if raw_skills else 'Not specified'}."
        )

        candidates.append({
            "candidate_id": f"C{i:03d}",
            "city": rng.choice(CITIES),
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text
        })

    return candidates


def generate_jobs(rng):
    jobs = []

    for i in range(1, JOB_COUNT + 1):

        required_count = rng.randint(2, 5)
        required = rng.sample(SKILLS, required_count)

        remaining = [s for s in SKILLS if s not in required]
        preferred = rng.sample(
            remaining,
            min(rng.randint(1, 3), len(remaining))
        )

        # Jobs are created between January and March.
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = datetime(2026, 3, 31, 23, 59, 59, tzinfo=timezone.utc)

        created_at = random_datetime(rng, start, end)

        # Include some messy formatting in job skills too.
        required_skills = [
            rng.choice(SKILL_VARIANTS[s])
            for s in required
        ]

        preferred_skills = [
            rng.choice(SKILL_VARIANTS[s])
            for s in preferred
        ]

        jobs.append({
            "job_id": f"J{i:03d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": created_at.isoformat().replace("+00:00", "Z")
        })

    return jobs


def generate_applications(rng, candidates, jobs):
    applications = []

    candidate_ids = [c["candidate_id"] for c in candidates]
    job_map = {j["job_id"]: j for j in jobs}

    created_dates = {
        j["job_id"]: datetime.fromisoformat(
            j["created_at"].replace("Z", "+00:00")
        )
        for j in jobs
    }

    candidate_map = {c["candidate_id"]: c for c in candidates}

    used_pairs = set()

    # Exactly 200 applications in each of six months.
    for month in range(1, 7):

        month_start = datetime(
            2026, month, 1, tzinfo=timezone.utc
        )

        last_day = monthrange(2026, month)[1]

        month_end = datetime(
            2026, month, last_day, 23, 59, 59,
            tzinfo=timezone.utc
        )

        eligible_jobs = [
            j for j in jobs
            if created_dates[j["job_id"]] <= month_end
        ]

        eligible_pairs = [
            (cid, j["job_id"])
            for cid in candidate_ids
            for j in eligible_jobs
            if (cid, j["job_id"]) not in used_pairs
        ]

        selected_pairs = rng.sample(eligible_pairs, 200)

        for candidate_id, job_id in selected_pairs:

            used_pairs.add((candidate_id, job_id))

            lower_bound = max(
                month_start,
                created_dates[job_id]
            )

            applied_at = random_datetime(
                rng, lower_bound, month_end
            )

            candidate = candidate_map[candidate_id]
            job = job_map[job_id]

            candidate_skills = {
                normalize_skill(s)
                for s in candidate["raw_skills"]
            }

            required_skills = {
                normalize_skill(s)
                for s in job["required_skills"]
            }

            overlap = len(candidate_skills & required_skills)

            match_ratio = overlap / len(required_skills)

            # Synthetic outcome; not a real hiring decision.
            shortlist_probability = 0.15 + (0.55 * match_ratio)

            shortlisted = int(
                rng.random() < shortlist_probability
            )

            applications.append({
                "candidate_id": candidate_id,
                "job_id": job_id,
                "applied_at": applied_at.isoformat().replace(
                    "+00:00", "Z"
                ),
                "shortlisted": shortlisted
            })

    return applications


def write_jsonl(records, output_path):
    """Write stable, byte-reproducible JSONL."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open(
        "w", encoding="utf-8", newline="\n"
    ) as file:
        for record in records:
            line = json.dumps(
                record,
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":")
            )
            file.write(line + "\n")


def generate_dataset(output_dir="data/synthetic", seed=42):
    rng = random.Random(seed)

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    applications = generate_applications(
        rng, candidates, jobs
    )

    output_dir = Path(output_dir)

    write_jsonl(
        candidates,
        output_dir / "candidates.jsonl"
    )

    write_jsonl(
        jobs,
        output_dir / "jobs.jsonl"
    )

    write_jsonl(
        applications,
        output_dir / "applications.jsonl"
    )

    return {
        "candidates": candidates,
        "jobs": jobs,
        "applications": applications
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate reproducible synthetic Resume Matcher data."
    )

    parser.add_argument(
        "--seed", type=int, default=42
    )

    parser.add_argument(
        "--output-dir",
        default="data/synthetic"
    )

    args = parser.parse_args()

    result = generate_dataset(
        output_dir=args.output_dir,
        seed=args.seed
    )

    print("Dataset generation completed!")
    print("Candidates:", len(result["candidates"]))
    print("Jobs:", len(result["jobs"]))
    print("Applications:", len(result["applications"]))
    print("Output directory:", args.output_dir)
