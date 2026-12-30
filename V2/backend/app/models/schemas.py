from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class EventStructure(BaseModel):
    event_type: Literal[
        "interpersonal_conflict",
        "loss",
        "uncertainty",
        "pressure",
        "disappointment",
        "transition",
        "isolation",
        "achievement_strain",
        "health_concern",
        "other",
    ]
    actors: list[Literal["authority_figure", "peer", "romantic_partner", "institutional_system", "self"]]
    action_taken: Literal["compliance", "refusal", "avoidance", "confrontation", "withdrawal"]
    action_desired: Literal["compliance", "refusal", "avoidance", "confrontation", "withdrawal"]
    outcome: Literal["internal_distress", "external_conflict", "relief", "unresolved"]


class ConstraintField(BaseModel):
    freedom_to_refuse: float = Field(ge=0.0, le=1.0)
    conflict_cost: float = Field(ge=0.0, le=1.0)
    relationship_risk: float = Field(ge=0.0, le=1.0)
    expectation_pressure: float = Field(ge=0.0, le=1.0)
    power_asymmetry: float = Field(ge=0.0, le=1.0)
    emotional_safety: float = Field(ge=0.0, le=1.0)


class InternalReactionDynamics(BaseModel):
    primary_reaction: Literal[
        "inhibition",
        "rumination",
        "anger",
        "sadness",
        "fear",
        "numbness",
        "relief",
    ]
    secondary_reaction: Optional[
        Literal[
            "inhibition",
            "rumination",
            "anger",
            "sadness",
            "fear",
            "numbness",
            "relief",
        ]
    ] = None
    after_effects: list[Literal["guilt", "self_disappointment", "resentment", "anxiety", "relief", "shame"]]
    intensity: float = Field(ge=0.0, le=1.0)
    duration: Literal["immediate", "lingering", "chronic"]


class MeaningMaking(BaseModel):
    self_interpretation: Literal[
        "I_should_have_done_better",
        "they_were_unfair",
        "this_is_just_how_it_is",
        "I_had_no_choice",
        "I_made_the_right_call",
    ]
    perceived_failure: bool
    identity_threat: Literal["competence", "moral_standing", "belonging", "autonomy", "none"]
    control_belief: Literal["had_choice_but_failed", "had_no_choice", "unclear"]
    fairness_evaluation: Literal["self_blame", "external_blame", "shared", "unclear"]


class TemporalPatterning(BaseModel):
    is_recurring: bool
    pattern_signature: str = Field(min_length=3, max_length=200)
    progression: Literal["improving", "stable", "worsening"]
    resolution_state: Literal["unresolved", "emerging_clarity", "partial_resolution", "integrated", "reopened"]


class LanguageField(BaseModel):
    energy_level: Literal["low", "medium", "high"]
    abstraction_level: Literal["concrete", "mixed", "abstract"]
    sentence_rhythm: Literal["short", "mixed", "flowing"]
    vocabulary_density: Literal["simple", "balanced", "analytical"]
    emotional_intensity: Literal["low", "medium", "high"]


class LanguageExpression(BaseModel):
    tone: Literal["self-critical", "neutral", "analytical", "overwhelmed", "resigned", "hopeful"]
    certainty: Literal["low", "medium", "high"]
    emotional_directness: Literal["low", "medium", "high"]
    key_phrases_mirrored: list[str]
    language_field: LanguageField


class NarrativeStructure(BaseModel):
    event: EventStructure
    constraints: ConstraintField
    reaction: InternalReactionDynamics
    meaning: MeaningMaking
    temporal: TemporalPatterning
    language: LanguageExpression
    confidence_score: float = Field(ge=0.0, le=1.0)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: Optional[str] = None
    casual_mode: bool = False


class ChatResponse(BaseModel):
    session_id: str
    response_text: str
    identity_stripped_input: str
    safety_mode: str
    narrative_structure: NarrativeStructure


class EmergencyResource(BaseModel):
    label: str
    region: str
    contact: str
    type: str


class SessionTurn(BaseModel):
    turn_id: int
    turn_index: int
    identity_stripped_input: Optional[str] = None
    response_text: Optional[str] = None
    safety_mode: Optional[str] = None
    narrative_structure: NarrativeStructure
    created_at: datetime


class SessionTurnsResponse(BaseModel):
    session_id: str
    turns: list[SessionTurn]


class SessionDeleteResponse(BaseModel):
    session_id: str
    deleted: bool


class JournalSuggestRequest(BaseModel):
    session_id: str = Field(min_length=4, max_length=64)
    max_suggestions: int = Field(default=5, ge=1, le=20)


class JournalSuggestResponse(BaseModel):
    session_id: str
    suggested_turn_ids: list[int]
    reasoning_labels: list[str]


class JournalCreateRequest(BaseModel):
    session_id: str = Field(min_length=4, max_length=64)
    selected_turn_ids: list[int] = Field(min_length=1)
    entry_title: Optional[str] = Field(default=None, max_length=200)
    user_reflection_text: Optional[str] = Field(default=None, max_length=5000)


class JournalEntryResponse(BaseModel):
    entry_id: int
    session_id: str
    selected_turn_ids: list[int]
    reasoning_labels: list[str]
    entry_title: Optional[str] = None
    user_reflection_text: Optional[str] = None
    summary_snapshot: str
    created_at: datetime
    updated_at: datetime


class JournalListResponse(BaseModel):
    entries: list[JournalEntryResponse]


class JournalUpdateRequest(BaseModel):
    entry_title: Optional[str] = Field(default=None, max_length=200)
    user_reflection_text: Optional[str] = Field(default=None, max_length=5000)


class JournalDeleteResponse(BaseModel):
    entry_id: int
    deleted: bool
