from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime

class StakeholderRole(str, Enum):
    REGIONAL_DIRECTOR = "RegionalDirector"
    COMMUNITY_DELEGATE = "CommunityDelegate"
    FEDERAL_GOV_REP = "FederalGovRep"
    INTERNATIONAL_NGO_REP = "InternationalNGORep"

class NegotiationTone(str, Enum):
    COOPERATIVE = "Cooperative"
    NEUTRAL = "Neutral"
    CONTENTIOUS = "Contentious"

class TimePressure(str, Enum):
    ONE_MONTH = "1 Month"
    SIX_MONTHS = "6 Months"
    NO_DEADLINE = "No Deadline"

class Visibility(str, Enum):
    CLOSED_DOOR = "Closed-Door"
    LOCAL_PRESS = "Local Press"
    GLOBAL_LIVESTREAM = "Global Livestream"

class Difficulty(str, Enum):
    EASY = "Easy"
    MODERATE = "Moderate"
    HARD = "Hard"

class RoleConfiguration(BaseModel):
    role: StakeholderRole
    tone: NegotiationTone = NegotiationTone.NEUTRAL
    time_pressure: TimePressure = TimePressure.SIX_MONTHS
    visibility: Visibility = Visibility.LOCAL_PRESS
    difficulty: Difficulty = Difficulty.MODERATE
    
class Message(BaseModel):
    speaker: StakeholderRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    message_type: Literal["statement", "response", "system"] = "statement"
    
class ConversationState(BaseModel):
    messages: List[Message] = []
    current_speaker: Optional[StakeholderRole] = None
    turn_count: int = 0
    phase: str = "initialization"
    user_role: Optional[StakeholderRole] = None
    ai_roles: List[StakeholderRole] = []