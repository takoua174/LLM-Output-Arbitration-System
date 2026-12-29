"""Reject quotes that do not appear in the evaluated response."""

from pydantic import model_validator
from arbiter.models import CriticOutput

def output_model_for(response: str) -> type[CriticOutput]:
    """Build a CriticOutput schema that checks quotes against this response.

    The check runs during Pydantic validation, so instructor sends the error
    back to the model and asks it to try again.
    """

    class CheckedCriticOutput(CriticOutput):
        @model_validator(mode="after")
        def quotes_exist(self) -> "CheckedCriticOutput":
            invented = [
                issue.quote
                for issue in self.issues
                if issue.quote is not None and issue.quote not in response
            ]
            if invented:
                raise ValueError(
                    "these quotes are not in the response; copy the text exactly: "
                    + "; ".join(repr(q) for q in invented)
                )
            return self

    return CheckedCriticOutput