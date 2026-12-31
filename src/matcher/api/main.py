from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request

from matcher.api.engine import load_matcher

from matcher.api.schemas import (
    MatchRequest,
    MatchResponse,
    HealthResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialize the matching engine once during startup.
    """

    app.state.matcher = load_matcher()

    yield

    app.state.matcher = None


app = FastAPI(
    title="Resume Matcher API",
    description=(
        "AI-powered resume and job matching service "
        "using taxonomy normalization and hybrid ranking."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get(
    "/healthz",
    response_model=HealthResponse,
)
def health_check(request: Request):

    matcher = getattr(
        request.app.state,
        "matcher",
        None,
    )

    if matcher is None:
        raise HTTPException(
            status_code=503,
            detail="Matching engine is not available",
        )

    return HealthResponse(
        status="ok",
        model_version=matcher.model_version,
    )


@app.post(
    "/api/v1/match",
    response_model=MatchResponse,
)
def match_resume(
    payload: MatchRequest,
    request: Request,
):

    matcher = getattr(
        request.app.state,
        "matcher",
        None,
    )

    if matcher is None:
        raise HTTPException(
            status_code=503,
            detail="Matching engine is not available",
        )

    start = perf_counter()

    result = matcher.match(
        candidate_resume=payload.candidate_resume,
        candidate_years_exp=payload.candidate_years_exp,
        job_title=payload.job_title,
        required_skills=payload.required_skills,
        preferred_skills=payload.preferred_skills,
        required_experience=payload.required_experience,
    )

    latency = (perf_counter() - start) * 1000

    return MatchResponse(
        score=result["score"],
        matched_required=result["matched_required"],
        missing_required=result["missing_required"],
        model_version=result["model_version"],
        latency_ms=round(latency, 2),
        request_id=f"req_{uuid4().hex[:8]}",
    )
