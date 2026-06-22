from collections import defaultdict

from sqlalchemy.orm import Session, joinedload

from app.exceptions.course import CourseNotFoundException, CoursePermissionException
from app.models.chapter import Chapter
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.lesson import Lesson
from app.models.note import LessonNote
from app.models.user import User
from app.schemas.note import NoteCreate, NoteUpdate
from app.services.audit_service import AuditService


class NoteService:
    @staticmethod
    def _check_enrollment(db: Session, user: User, course_id: int) -> None:
        enrollment = db.query(Enrollment).filter_by(user_id=user.id, course_id=course_id).first()
        if not enrollment:
            raise CoursePermissionException("只有已购学员才能写笔记")

    @staticmethod
    def upsert_note(db: Session, user: User, payload: NoteCreate, ip_address: str | None = None) -> LessonNote:
        lesson = db.get(Lesson, payload.lesson_id)
        if not lesson:
            raise CourseNotFoundException("课时不存在")
        course_id = lesson.chapter.course_id
        NoteService._check_enrollment(db, user, course_id)
        note = db.query(LessonNote).filter_by(user_id=user.id, lesson_id=payload.lesson_id).first()
        if note:
            before = {"content": note.content}
            note.content = payload.content
            AuditService.record(
                db,
                user_id=user.id,
                action="UPDATE",
                entity="LessonNote",
                entity_id=str(note.id),
                before_data=before,
                after_data={"content": payload.content},
                ip_address=ip_address,
            )
        else:
            note = LessonNote(user_id=user.id, course_id=course_id, lesson_id=payload.lesson_id, content=payload.content)
            db.add(note)
            db.flush()
            AuditService.record(
                db,
                user_id=user.id,
                action="CREATE",
                entity="LessonNote",
                entity_id=str(note.id),
                after_data={"lesson_id": payload.lesson_id, "content": payload.content},
                ip_address=ip_address,
            )
        db.commit()
        db.refresh(note)
        return note

    @staticmethod
    def update_note(db: Session, user: User, note_id: int, payload: NoteUpdate, ip_address: str | None = None) -> LessonNote:
        note = db.get(LessonNote, note_id)
        if not note:
            raise CourseNotFoundException("笔记不存在")
        if note.user_id != user.id:
            raise CoursePermissionException("无权修改他人笔记")
        before = {"content": note.content}
        note.content = payload.content
        AuditService.record(
            db,
            user_id=user.id,
            action="UPDATE",
            entity="LessonNote",
            entity_id=str(note.id),
            before_data=before,
            after_data={"content": payload.content},
            ip_address=ip_address,
        )
        db.commit()
        db.refresh(note)
        return note

    @staticmethod
    def delete_note(db: Session, user: User, note_id: int, ip_address: str | None = None) -> None:
        note = db.get(LessonNote, note_id)
        if not note:
            raise CourseNotFoundException("笔记不存在")
        if note.user_id != user.id:
            raise CoursePermissionException("无权删除他人笔记")
        before = {"lesson_id": note.lesson_id, "content": note.content}
        db.delete(note)
        AuditService.record(
            db,
            user_id=user.id,
            action="DELETE",
            entity="LessonNote",
            entity_id=str(note_id),
            before_data=before,
            ip_address=ip_address,
        )
        db.commit()

    @staticmethod
    def get_note_by_lesson(db: Session, user: User, lesson_id: int) -> LessonNote | None:
        lesson = db.get(Lesson, lesson_id)
        if not lesson:
            raise CourseNotFoundException("课时不存在")
        course_id = lesson.chapter.course_id
        enrollment = db.query(Enrollment).filter_by(user_id=user.id, course_id=course_id).first()
        if not enrollment:
            raise CoursePermissionException("只有已购学员才能查看笔记")
        return db.query(LessonNote).filter_by(user_id=user.id, lesson_id=lesson_id).first()

    @staticmethod
    def list_notes_by_course(db: Session, user: User, course_id: int) -> list[LessonNote]:
        NoteService._check_enrollment(db, user, course_id)
        return (
            db.query(LessonNote)
            .options(joinedload(LessonNote.lesson))
            .filter(LessonNote.user_id == user.id, LessonNote.course_id == course_id)
            .order_by(LessonNote.updated_at.desc())
            .all()
        )

    @staticmethod
    def list_all_notes_grouped(db: Session, user: User) -> list[dict]:
        notes = (
            db.query(LessonNote)
            .options(joinedload(LessonNote.course), joinedload(LessonNote.lesson).joinedload(Lesson.chapter))
            .filter(LessonNote.user_id == user.id)
            .order_by(LessonNote.updated_at.desc())
            .all()
        )
        grouped: dict[int, dict] = {}
        for note in notes:
            if note.course_id not in grouped:
                grouped[note.course_id] = {
                    "course_id": note.course_id,
                    "course": note.course,
                    "note_count": 0,
                    "notes": [],
                }
            grouped[note.course_id]["note_count"] += 1
            grouped[note.course_id]["notes"].append(note)
        return list(grouped.values())
