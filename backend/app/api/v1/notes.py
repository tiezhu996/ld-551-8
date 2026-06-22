from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.note import NoteByCourseGroup, NoteCreate, NoteResponse, NoteUpdate, NoteWithLessonResponse
from app.services.note_service import NoteService

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteResponse)
def upsert_note(payload: NoteCreate, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return NoteService.upsert_note(db, user, payload, request.client.host if request.client else None)


@router.put("/{note_id}", response_model=NoteResponse)
def update_note(note_id: int, payload: NoteUpdate, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return NoteService.update_note(db, user, note_id, payload, request.client.host if request.client else None)


@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    NoteService.delete_note(db, user, note_id, request.client.host if request.client else None)


@router.get("/lesson/{lesson_id}", response_model=NoteResponse | None)
def get_note_by_lesson(lesson_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return NoteService.get_note_by_lesson(db, user, lesson_id)


@router.get("/course/{course_id}", response_model=list[NoteWithLessonResponse])
def list_notes_by_course(course_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return NoteService.list_notes_by_course(db, user, course_id)


@router.get("/grouped", response_model=list[NoteByCourseGroup])
def list_notes_grouped(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return NoteService.list_all_notes_grouped(db, user)
