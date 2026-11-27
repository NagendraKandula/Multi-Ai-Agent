from typing import Any, Optional, Union
from pydantic import BaseModel


class StartRequest(BaseModel):
    businessName: Optional[str] = None
    problemSolving: Optional[str] = None
    constraint: Optional[str] = None
    selectedAgents: Optional[list[str]] = None


class MessageRequest(BaseModel):
    message: str
    onboardingData: dict[str, Any]


class SummaryRequest(BaseModel):
    transcript: Union[str, list[str]]
    onboardingData: dict[str, Any] = {}
    agenda: Optional[str] = None


class ExecuteRequest(BaseModel):
    task: str
    startupContext: Any = None
