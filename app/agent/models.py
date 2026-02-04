from typing import Optional, Literal
from pydantic import BaseModel, Field, constr

class Creative(BaseModel):
    text: str = Field(..., max_length=100, description="Ad text content, max 100 chars")
    cta: str = Field(..., description="Call to Action (e.g., 'Shop Now')")
    music_id: Optional[str] = Field(None, description="TikTok Music ID")
    music_source: Literal["library", "custom", "none"] = Field(..., description="Source of the music")

class AdPayload(BaseModel):
    campaign_name: str = Field(..., min_length=3, description="Campaign Name, min 3 chars")
    objective: Literal["Traffic", "Conversions"] = Field(..., description="Campaign Objective")
    creative: Creative

class AgentState(BaseModel):
    step: str = "init"
    history: list = []
    current_payload: Optional[dict] = {}
