from datetime import datetime

from pydantic import BaseModel

from app.schemas.course import CourseResponse
from app.schemas.lesson import LessonResponse


class NoteBase(BaseModel):
    content: str


class NoteCreate(NoteBase):
    lesson_id: int


class NoteUpdate(BaseModel):
    content: str


class NoteResponse(NoteBase):
    id: int
    user_id: int
    course_id: int
    lesson_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class NoteWithLessonResponse(NoteResponse):
    lesson: LessonResponse | None = None


class NoteWithCourseAndLessonResponse(NoteResponse):
    course: CourseResponse | None = None
    lesson: LessonResponse | None = None


class NoteByCourseGroup(BaseModel):
    course_id: int
    course: CourseResponse | None = None
    note_count: int
    notes: list[NoteWithLessonResponse]
