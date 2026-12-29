"""Data contract shared by every critic."""
from enum import StrEnum
from pydantic import BaseModel, Field, field_validator, model_validator

class Dimension(StrEnum):
    """defines the 3 critic dimensions"""
    ACCURACY = "accuracy"
    LOGIC = "logic"
    COMPLETENESS = "completeness" 

class ArbitrationInput(BaseModel):
    """the input to pass to the critic."""
    response: str
    # the question asked to the llm , needed to check completeness
    prompt: str | None = None 

    @field_validator("response")
    @classmethod
    def response_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("response must not be blank")
        return value

    #this validator ensures that if the prompt is empty or contains only whitespace, it is converted to None
    @field_validator("prompt")
    @classmethod
    def blank_prompt_is_none(cls, value: str | None) -> str | None:
        return value if value and value.strip() else None

class Issue(BaseModel):
    """one problem in the response reported by the critic."""
    quote: str | None = Field(
        None, description="Text copied exactly from the response of the LLM. Null for omissions."
    )
    missing_requirement: str | None = Field(
        None, description="What was asked for but not answered."
    )
    description: str = Field(min_length=1, description="The problem.")
    severity: int = Field(
        ge=1, le=5, description="1 = cosmetic, 5 = makes the response wrong or harmful."
    )

    @field_validator("quote", "missing_requirement")
    @classmethod
    def blank_is_none(cls, value: str | None) -> str | None:
        return value if value and value.strip() else None

    @model_validator(mode="after")
    def has_evidence(self) -> "Issue":
        if self.quote is None and self.missing_requirement is None:
            raise ValueError("an issue needs a quote or a missing_requirement because where is your evidence 🤔")
        return self

class CriticOutput(BaseModel):
    """The output of one critique."""

    score: int = Field(ge=1, le=5, description="5 = no meaningful problems.")
    issues: list[Issue] = Field(description="Empty if there are no problems.")
    confidence: float = Field(
        ge=0.0, le=1.0, description="How sure you are of this assessment."
    )

class Critique(CriticOutput):
    dimension: Dimension


class NotAssessed(BaseModel):
    """Returned when a dimension cannot be judged from the input."""

    dimension: Dimension
    reason: str

