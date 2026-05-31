"""OceanWatch — Common Pydantic Schemas"""

from datetime import datetime
from typing import Any, Generic, List, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ResponseEnvelope(BaseModel, Generic[T]):
    """Standard API response wrapper."""
    success: bool = True
    message: str = "OK"
    data: Optional[T] = None
    errors: Optional[List[str]] = None


class PaginationMeta(BaseModel):
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_prev: bool


class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "OK"
    data: List[T] = []
    pagination: PaginationMeta


class HealthResponse(BaseModel):
    status: str = "healthy"
    version: str
    environment: str
    database: str = "connected"
    redis: str = "connected"
    timestamp: datetime
