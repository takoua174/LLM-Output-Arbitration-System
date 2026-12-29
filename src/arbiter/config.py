"""Load the critic-to-model assignment from a TOML file."""
import tomllib
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from arbiter.models import Dimension
class Provider(StrEnum):
    """defines the model providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    QWEN = "qwen"
    DEEPSEEK = "deepseek"


class CriticConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: Provider
    model: str = Field(min_length=1)
    max_retries: int = Field(2, ge=0, le=5)  # retries after the first attempt
    
class Config(BaseModel):
    model_config = ConfigDict(extra="forbid")

    critics: dict[Dimension, CriticConfig]

def load_config(path: str | Path = "config.toml") -> Config:
    with open(path, "rb") as file:
        return Config.model_validate(tomllib.load(file))
