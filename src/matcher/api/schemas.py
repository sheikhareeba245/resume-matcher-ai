from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class MatchRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        protected_namespaces=(),
    )

    candidate_resume: str = Field(min_length=1)
    candidate_years_exp: float = Field(ge=0, le=60)

    job_title: str = Field(min_length=1, max_length=200)
    required_experience: float = Field(default=0.0, ge=0, le=60)

    required_skills: list[str] = Field(max_length=100)
    preferred_skills: list[str] = Field(
        default_factory=list,
        max_length=100,
    )

    @field_validator("candidate_resume")
    @classmethod
    def validate_resume_size(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 50 * 1024:
            raise ValueError("Resume text must not exceed 50KB")

        if not value.strip():
            raise ValueError("Resume text cannot be blank")

        return value.strip()

    @field_validator("job_title")
    @classmethod
    def validate_job_title(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Job title cannot be blank")

        return value.strip()

    @field_validator("required_skills", "preferred_skills")
    @classmethod
    def validate_skills(cls, values: list[str]) -> list[str]:
        cleaned = []

        for skill in values:
            if not isinstance(skill, str) or not skill.strip():
                raise ValueError("Skill names cannot be blank")

            cleaned.append(skill.strip())

        return cleaned

    @model_validator(mode="after")
    def validate_total_skills(self):
        total = len(self.required_skills) + len(self.preferred_skills)

        if total > 100:
            raise ValueError("Total skills cannot exceed 100")

        return self


class MatchResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    score: float = Field(ge=0, le=100)
    matched_required: list[str]
    missing_required: list[str]
    model_version: str
    latency_ms: float = Field(ge=0)
    request_id: str


class HealthResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    status: str
    model_version: str
