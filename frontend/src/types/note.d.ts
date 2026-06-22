import type { Course } from '@/types/course'
import type { Lesson } from '@/types/lesson'

export interface LessonNote {
  id: number
  user_id: number
  course_id: number
  lesson_id: number
  content: string
  created_at: string
  updated_at: string
}

export interface NoteWithLesson extends LessonNote {
  lesson?: Lesson
}

export interface NoteWithCourseAndLesson extends LessonNote {
  course?: Course
  lesson?: Lesson
}

export interface NoteByCourseGroup {
  course_id: number
  course?: Course
  note_count: number
  notes: NoteWithLesson[]
}
