"""The generic critic: one class, configured by a role and a model."""

import secrets
from typing import Any

from arbiter.config import Config, CriticConfig
from arbiter.models import ArbitrationInput, Critique, Dimension, NotAssessed
from arbiter.providers import create_client, request_options
from arbiter.quotes import output_model_for
from arbiter.roles import ROLES, Role

class CriticError(RuntimeError):
    """A critic could not produce a valid critique."""

    def __init__(self, dimension: Dimension, cause: Exception) -> None:
        super().__init__(f"{dimension} critic failed: {cause}")
        self.dimension = dimension

def build_user_message(data: ArbitrationInput) -> str:
    # A random suffix stops the evaluated text from closing the tags itself.
    # to orgainize the input nad for security reasons
    tag = secrets.token_hex(4)
    parts = []
    if data.prompt is not None:
        parts.append(f"<prompt-{tag}>\n{data.prompt}\n</prompt-{tag}>")
    parts.append(f"<response-{tag}>\n{data.response}\n</response-{tag}>")
    return "\n\n".join(parts)

class Critic:
    def __init__(self, role: Role, config: CriticConfig, client: Any) -> None:
        self.role = role
        self.config = config
        self._client = client

    def review(self, data: ArbitrationInput) -> Critique | NotAssessed:
        if self.role.needs_prompt and data.prompt is None:
            return NotAssessed(
                dimension=self.role.dimension,
                reason="the needed prompt was not provided in the input",
            )
        try:
            output = self._client.chat.completions.create(
                model=self.config.model,
                response_model=output_model_for(data.response),
                max_retries=self.config.max_retries,
                messages=[
                    {"role": "system", "content": self.role.system_prompt},
                    {"role": "user", "content": build_user_message(data)},
                ],
                **request_options(self.config.provider),
            )
        except Exception as error:  # SDK, network and validation failures
            # from error means preserve the original exception as the cause of the new exception
            raise CriticError(self.role.dimension, error) from error
        return Critique(dimension=self.role.dimension, **output.model_dump())

def build_critic(dimension: Dimension, config: Config) -> Critic:
    critic_config = config.critics[dimension]
    return Critic(
        ROLES[dimension], critic_config, create_client()
    )