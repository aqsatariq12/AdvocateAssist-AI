"""Agent 3: chooses the legal specialization for a case (Agno structured output).

It does NOT touch your two existing agents. It uses the same Gemini model and
Agno's `output_schema`, so the answer is a validated Pydantic object, not free text.
"""
import logging
import os
from typing import Literal

from agno.agent import Agent
from agno.models.google import Gemini
from pydantic import BaseModel, Field, create_model

from backend.core import agno_bridge
from backend.core.config import get_settings

log = logging.getLogger(__name__)

NONE = "NONE"

INSTRUCTIONS = [
    "You route legal cases for a Pakistani legal assistance platform.",
    "You receive a short case description and a numbered list of the legal specializations "
    "for which a verified advocate is currently available.",
    "Choose the ONE specialization from the list that best matches the main legal issue of the case.",
    "Base your choice only on the facts in the case description. Do not invent facts.",
    f"If no specialization in the list clearly fits the case, answer {NONE}. "
    f"Never pick the closest-sounding option just to avoid answering {NONE}.",
    "Copy the specialization exactly as written in the list.",
    "Give a short, plain-language reason in one sentence.",
]


def _build_schema(options: list[str]):
    """Output model whose `specialization` can only be one of the options or NONE."""
    choice = Literal[tuple(options + [NONE])]  # type: ignore[valid-type]
    return create_model(
        "SpecializationChoice",
        specialization=(choice, Field(description="Exactly one value from the list, or NONE")),
        reason=(str, Field(description="One short sentence explaining the choice")),
        __base__=BaseModel,
    )


def _model_id() -> str:
    settings = get_settings()
    return settings.matching_model_id or agno_bridge.agent_module().agent.model.id


def choose(case_text: str, options: list[str]) -> tuple[str | None, str | None]:
    """Return (specialization or None, reason). Never raises for a 'no match' answer."""
    schema = _build_schema(options)
    agent = Agent(
        model=Gemini(id=_model_id(), temperature=0.0, api_key=os.getenv("GEMINI_API_KEY")),
        instructions=INSTRUCTIONS,
        output_schema=schema,
        markdown=False,
    )
    numbered = "\n".join(f"{i}. {name}" for i, name in enumerate(options, start=1))
    run = agent.run(f"Available specializations:\n{numbered}\n\nCase description:\n{case_text}")

    content = run.content
    if isinstance(content, BaseModel):
        data = content.model_dump()
    elif isinstance(content, dict):
        data = content
    else:  # parsing failed: Agno may leave raw text
        log.warning("Matching agent returned unstructured output")
        return None, None

    chosen = data.get("specialization")
    reason = data.get("reason")
    if chosen in options:
        return chosen, reason
    return None, reason
