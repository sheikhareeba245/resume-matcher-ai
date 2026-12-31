
# Resume Matcher AI

An AI-powered resume matching project designed to help
recruiters identify suitable candidates based on job
requirements, skills, and experience.

## Project Overview

This project builds a reproducible foundation for an
AI-based resume matching system.

Week 1 focuses on generating synthetic candidate profiles,
job postings, and application outcomes.

## Dataset

| Dataset | Records |
|---|---:|
| Candidates | 300 |
| Job Postings | 60 |
| Application Outcomes | 1,200 |

The synthetic data includes:
- Mixed skill casing and whitespace.
- Skill aliases such as Node.js and NodeJS.
- Fresh graduate and sparse profiles.
- Six months of application timestamps.

## Project Structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── __init__.py
│       ├── data_gen.py
│       ├── taxonomy/
│       ├── ranking/
│       ├── safety/
│       └── api/
├── tests/
│   └── test_data_gen.py
├── data/
│   └── synthetic/
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
└── README.md
```

## Setup (3 Steps)

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/resume-matcher-ai.git
cd resume-matcher-ai
```

### 2. Create an environment and install dependencies

```bash
python -m venv .venv
```

Activate it:

Linux/macOS:
```bash
source .venv/bin/activate
```

Windows:
```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Generate synthetic data

```bash
python src/matcher/data_gen.py --seed 42
```

Generated files:

- data/synthetic/candidates.jsonl
- data/synthetic/jobs.jsonl
- data/synthetic/applications.jsonl

## Run Tests

```bash
python -m pytest -v
```

## Reproducibility

The generator uses a fixed random seed.

Running the generator with the same seed produces
byte-identical JSONL datasets.

## Technology Stack

- Python
- FastAPI
- Pydantic
- Scikit-learn
- Pytest
- Git and GitHub

## Privacy and API Requirements

All Week 1 records are synthetic.
No real candidate information or paid API keys are required.

## Project Status

Week 1 - Repository Bootstrap and Synthetic Data Generation.
