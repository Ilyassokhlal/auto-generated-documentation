from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime

class StudentCreate(BaseModel):
    """Schema for adding a new student"""
    name: str = Field(
        min_length=1, max_length=100,
        description="The name of the student.",
        examples=["Alex Kanton"]
    )
    email: str = Field(
        min_length=1, max_length=100,
        description="The email address of the student.",
        examples=["alex.kanton@example.com"]
    )
    grade_level: int = Field(
        ge=1, le=12,
        description="The grade level of the student.",
        examples=[4]
    )
    gpa: Optional[float] = Field(
        default=None, gt=0,
        description="The GPA of the student.",
        examples=[3.5]
    )
    is_enrolled: bool = Field(
        default=True,
        description="Indicates if the student is currently enrolled.",
        examples=[True]
        )

class StudentUpdate(BaseModel):
    """Schema for fully updating a student"""
    name: str = Field(
        min_length=1, max_length=100,
        description="The name of the student.",
        examples=["Alex Kanton"]
    )
    email: str = Field(
        min_length=1, max_length=100,
        description="The email address of the student.",
        examples=["alex.kanton@example.com"]
    )
    grade_level: int = Field(
        ge=1, le=12,
        description="The grade level of the student.",
        examples=[4]
    )
    gpa: Optional[float] = Field(
        default=None, gt=0,
        description="The GPA of the student.",
        examples=[3.5]
    )
    is_enrolled: bool = Field(
        default=True,
        description="Indicates if the student is currently enrolled.",
        examples=[True]
    )

class StudentPatch(BaseModel):
    """Schema for partially updating a student"""
    name: Optional[str] = Field(
        default=None, max_length=100,
        description="The name of the student.",
        examples=["Alex Kanton"]
    )
    email: Optional[str] = Field(
        default=None, max_length=100,
        description="The email address of the student.",
        examples=["alex.kanton@example.com"]
    )
    grade_level: Optional[int] = Field(
        default=None, ge=1, le=12,
        description="The grade level of the student.",
        examples=[4]
    )
    gpa: Optional[float] = Field(
        default=None, gt=0,
        description="The GPA of the student.",
        examples=[3.5]
    )
    is_enrolled: Optional[bool] = Field(
        default=None,
        description="Indicates if the student is currently enrolled.",
        examples=[True]
    )

class StudentResponse(BaseModel):
    """Schema for returning a student"""
    id: int
    name: str
    email: str
    grade_level: int
    gpa: Optional[float]
    is_enrolled: bool
    created_at: datetime
    updated_at: datetime
    user_id: int

    model_config = ConfigDict(
        from_attributes = True,
        json_schema_extra = {
            "example": {
                "id": 1, "name": "Alex Kanton", "email": "alex.kanton@example.com", "grade_level": 4, "gpa": 3.5, "is_enrolled": True, "created_at": "2023-01-01T00:00:00", "updated_at": "2023-01-01T00:00:00", "user_id": 1
            }
        }
    )