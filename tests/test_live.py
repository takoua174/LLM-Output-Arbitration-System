"""Optional smoke tests against the configured live model providers."""

import os
from pathlib import Path

import pytest
from dotenv import dotenv_values, load_dotenv

from arbiter.config import load_config
from arbiter.critic import build_critic
from arbiter.models import ArbitrationInput, Critique, Dimension

ROOT = Path(__file__).resolve().parents[1]

LIVE_CASES = [
    pytest.param(
        Dimension.ACCURACY,
        None,
        "The capital of Australia is Sydney.",
        id="accuracy-catches-false-fact",
    ),
    pytest.param(
        Dimension.LOGIC,
        None,
        (
            "All mammals are warm-blooded. Dolphins are mammals. "
            "Therefore, dolphins are not warm-blooded."
        ),
        id="logic-catches-contradiction",
    ),
    pytest.param(
        Dimension.COMPLETENESS,
        "Name two planets larger than Earth and state the diameter of each.",
        "Jupiter is larger than Earth, with a diameter of about 140,000 km.",
        id="completeness-catches-omission",
    ),
]


@pytest.mark.live
@pytest.mark.parametrize(("dimension", "prompt", "response"), LIVE_CASES)
def test_live_critic_catches_planted_error(
    dimension: Dimension, prompt: str | None, response: str
) -> None:
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("SYBIL_API_KEY") or dotenv_values(ROOT / ".env").get(
        "SYBIL_API_KEY"
    )
    if not api_key:
        pytest.skip("SYBIL_API_KEY is not configured")

    critic = build_critic(dimension, load_config(ROOT / "config.toml"))
    result = critic.review(ArbitrationInput(response=response, prompt=prompt))

    assert isinstance(result, Critique)
    assert result.issues, f"{dimension} critic did not report the planted error"
    if dimension is Dimension.COMPLETENESS:
        assert any(issue.missing_requirement for issue in result.issues)
    else:
        assert any(issue.quote for issue in result.issues)
