"""One interface for calling different models through Sybil."""

import os
from typing import Any

import instructor
import openai
import dotenv
from arbiter.config import Provider

TIMEOUT_SECONDS = 120.0

SYBIL_BASE_URL = "https://api.hub.sybil.com/v1"


def create_client(**sdk_options: Any) -> instructor.Instructor:
    """Create an Instructor client connected to Sybil."""

    options = {
        "base_url": SYBIL_BASE_URL,
        "api_key": dotenv.dotenv_values().get("SYBIL_API_KEY"),
        "timeout": TIMEOUT_SECONDS,
        **sdk_options,
    }

    return instructor.from_openai(
        # 
        openai.OpenAI(**options),
        mode=instructor.Mode.JSON_SCHEMA,
    )


def request_options(provider: Provider) -> dict[str, Any]:
    """Extra request parameters required by specific providers."""

    return {}