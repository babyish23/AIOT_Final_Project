"""API 與內部交換用的結構。"""

from typing import Literal

from pydantic import BaseModel, Field

Fitness = Literal["novice", "intermediate", "experienced", "leader"]
Scenario = Literal["normal", "thunderstorm", "typhoon", "closure", "high_wind"]


class PlanRequest(BaseModel):
    query: str = ""
    route_id: str | None = None
    start_date: str | None = None
    fitness: Fitness | None = None
    party_size: int | None = Field(default=None, ge=1, le=12)
    load_kg: float | None = Field(default=None, ge=0, le=30)
    prior_ams: bool | None = None
    symptoms: list[str] = Field(default_factory=list)
    has_permit: bool | None = None
    has_hut: bool | None = None
    gear: list[str] | None = None
    scenario: Scenario = "normal"
    start_overrides: dict[str, str] = Field(default_factory=dict)
    seed: int = 42
