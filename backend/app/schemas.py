from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class PriorityEnum(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


# ===== Task Schemas =====
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, description="Task title (required, non-empty)")
    description: Optional[str] = Field(None, description="Task description (optional)")
    priority: PriorityEnum = Field(PriorityEnum.MEDIUM, description="Task priority")
    column_id: int = Field(..., description="Column ID where task belongs")


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None
    priority: Optional[PriorityEnum] = None
    column_id: Optional[int] = None


class TaskResponse(BaseModel):
    id: int
    column_id: int
    title: str
    description: Optional[str]
    priority: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ===== Column Schemas =====
class ColumnCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Column name (required)")
    position: int = Field(..., description="Column position on board")
    board_id: int = Field(..., description="Board ID")


class ColumnResponse(BaseModel):
    id: int
    board_id: int
    name: str
    position: int
    created_at: datetime
    tasks: List[TaskResponse] = []

    class Config:
        from_attributes = True


# ===== Board Schemas =====
class BoardCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Board name (required)")


class BoardResponse(BaseModel):
    id: int
    name: str
    created_at: datetime
    columns: List[ColumnResponse] = []

    class Config:
        from_attributes = True


# ===== Filter Schemas =====
class TaskFilterRequest(BaseModel):
    priority: Optional[str] = None
    search: Optional[str] = None


# ===== Error Response =====
class ErrorResponse(BaseModel):
    detail: str