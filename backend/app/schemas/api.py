"""Pydantic v2 request/response schemas matching API_CONTRACT.md."""

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

LangCode = Literal["hi", "gu", "en", "mr", "bn", "ta"]
EntityType = Literal["PROPRIETORSHIP", "PARTNERSHIP", "PVT_LTD", "LLP", "COOP"]


class ErrorEnvelope(BaseModel):
    error_code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class BusinessCreateRequest(BaseModel):
    business_name: str = Field(min_length=1, max_length=200)
    primary_activity: str = Field(default="packaged_snacks_manufacturing")
    operating_states: list[str] = Field(min_length=1)
    preferred_lang: LangCode = "en"
    entity_type: EntityType | None = None


class BusinessPatchRequest(BaseModel):
    business_name: str | None = Field(default=None, min_length=1, max_length=200)
    entity_type: EntityType | None = None
    operating_states: list[str] | None = Field(default=None, min_length=1)


class FactInput(BaseModel):
    fact_key: str = Field(min_length=1, max_length=64)
    value: Any
    unit: str | None = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class FactsCreateRequest(BaseModel):
    interaction_id: str | None = None
    facts: list[FactInput] = Field(min_length=1)


class FactConfirmRequest(BaseModel):
    confirmed: Literal[True]


class FactCorrectRequest(BaseModel):
    corrected_value: Any
    unit: str | None = None
    reason: str | None = None


class TranslateRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    source_lang: LangCode
    target_lang: LangCode


class SynthesizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    lang: LangCode


class EvaluationRequest(BaseModel):
    business_id: str
    eval_date: date | None = None


class EscalationCreateRequest(BaseModel):
    business_id: str
    evaluation_id: str
    trigger_type: Literal["CONFLICT", "NON_COMPLIANT", "OUT_OF_SCOPE", "LOW_CONFIDENCE"]
    notes: str | None = None
    conflicting_source_ids: list[str] | None = None


class BusinessCreateResponse(BaseModel):
    business_id: str
    created_at: datetime
