from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserProfileUpdate, UserResponse
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse, ResearchScopeCreate, TaskStatusResponse
from app.schemas.paper import PaperResponse, PaperAnalysisResponse, AuthorSchema, PaperAnalysisRequest
from app.schemas.analysis import (
    ResearchGapResponse, GapEvidenceResponse, ResearchOpportunityResponse,
    ResearchBlueprintResponse, LiteratureReviewResponse
)
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, SourceCitation
from app.schemas.report import ReportCreate, ReportResponse

__all__ = [
    "UserRegister", "UserLogin", "TokenResponse", "UserProfileUpdate", "UserResponse",
    "ProjectCreate", "ProjectUpdate", "ProjectResponse", "ResearchScopeCreate", "TaskStatusResponse",
    "PaperResponse", "PaperAnalysisResponse", "AuthorSchema", "PaperAnalysisRequest",
    "ResearchGapResponse", "GapEvidenceResponse", "ResearchOpportunityResponse",
    "ResearchBlueprintResponse", "LiteratureReviewResponse",
    "ChatMessageCreate", "ChatMessageResponse", "SourceCitation",
    "ReportCreate", "ReportResponse"
]

