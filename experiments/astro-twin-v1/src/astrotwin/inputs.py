"""Pydantic schemas for the two pipeline inputs and the JSON the final stage
returns.

Why pydantic
------------
We want exactly one place where a researcher can see the full shape of an
input and one place that complains loudly if a CLI prompt or settings.json
fixture is malformed. Both the interactive runner and the batch runner go
through these models.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

PRONOUNS = ("he", "she", "they")
VALUES_VOCAB = (
    "Autonomy",
    "Creative Expression",
    "Impact",
    "Financial stability",
    "Growth & learning",
    "Collaboration",
    "Recognition",
    "Work-life balance",
    "Innovation",
    "Service to others",
)


class BirthData(BaseModel):
    """Inputs that feed the cafeastrology.com scraper.

    All fields except `unknownTime` are required because the scraper form on
    cafeastrology rejects partial submissions. If `unknownTime` is True the
    hour/minute fields are still passed through but the form will check the
    "no time" box on the site.
    """

    name: str
    pronoun: Literal["he", "she", "they"] = "they"
    year: int = Field(ge=1900, le=2100)
    month: int = Field(ge=1, le=12)
    day: int = Field(ge=1, le=31)
    hour: int = Field(ge=0, le=23, default=12)
    minute: int = Field(ge=0, le=59, default=0)
    unknownTime: bool = False
    city: str

    @field_validator("name", "city")
    @classmethod
    def _non_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be empty")
        return v.strip()


class WorkEnvironmentSliders(BaseModel):
    """3 sliding scales from the Figma. Range [-2, +2]; 0 means neutral.

    Negative = first label, positive = second label. The labels in the
    Figma flow:
      structured_unstructured: -2 strongly structured ↔ +2 strongly unstructured
      solo_collaborative:      -2 strongly solo       ↔ +2 strongly collaborative
      steady_fast_paced:       -2 strongly steady     ↔ +2 strongly fast-paced
    """

    structured_unstructured: int = Field(ge=-2, le=2, default=0)
    solo_collaborative: int = Field(ge=-2, le=2, default=0)
    steady_fast_paced: int = Field(ge=-2, le=2, default=0)


class WorkValues(BaseModel):
    work_history: str
    education: str
    top_values: list[str] = Field(min_length=1, max_length=5)
    work_environment: WorkEnvironmentSliders
    energizing_moment: str

    @field_validator("top_values")
    @classmethod
    def _values_in_vocab(cls, v: list[str]) -> list[str]:
        unknown = [val for val in v if val not in VALUES_VOCAB]
        if unknown:
            raise ValueError(
                f"unknown value(s): {unknown}. Allowed: {list(VALUES_VOCAB)}"
            )
        return v


class FinalCard(BaseModel):
    """Schema enforced on the JSON that `shared.prompt_4` returns."""

    title: str
    industry: str
    pathDetails: str


class FinalOutput(BaseModel):
    overviewParagraph: str
    card: FinalCard
    closingInstruction: str
