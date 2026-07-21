"""Schemas for resume rewrite hallucination checking."""

from typing import Literal

from pydantic import BaseModel, Field


class HallucinationRiskItem(BaseModel):
    """One unsupported or risky claim in a rewritten resume."""

    risk_type: Literal[
        "unsupported_skill",
        "unsupported_metric",
        "unsupported_experience",
        "unsupported_company",
        "unsupported_award",
        "overstated_responsibility",
        "other",
    ] = Field(default="other", description="Risk category.")
    severity: Literal["low", "medium", "high"] = Field(default="medium", description="Risk severity.")
    rewritten_claim: str = Field(default="", description="Claim found in the rewritten content.")
    resume_evidence: str = Field(default="", description="Original resume evidence supporting this claim.")
    reason: str = Field(default="", description="Why this claim is risky or unsupported.")
    suggested_fix: str = Field(default="", description="Safer wording or action.")


class HallucinationCheckResult(BaseModel):
    """Final hallucination check result for resume rewrite output."""

    has_risk: bool = Field(default=False, description="Whether risky claims were found.")
    safe_to_use: bool = Field(default=True, description="Whether the rewrite is safe to use directly.")
    risk_items: list[HallucinationRiskItem] = Field(default_factory=list)
    checked_claims: list[str] = Field(default_factory=list, description="Important claims reviewed.")
    summary: str = Field(default="", description="Short final check summary.")
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Check confidence from 0 to 1.",
    )
