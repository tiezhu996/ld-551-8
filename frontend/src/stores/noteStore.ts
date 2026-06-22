import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { LessonNote, NoteByCourseGroup, NoteWithLesson } from '@/types/note'
import request from '@/utils/request'

export const useNoteStore = defineStore('note', () => {
  const currentNote = ref<LessonNote | null>(null)
  const courseNotes = ref<NoteWithLesson[]>([])
  const groupedNotes = ref<NoteByCourseGroup[]>([])
  const saving = ref(false)

  async function fetchNoteByLesson(lessonId: number) {
    const data = await request.get<unknown, LessonNote | null>(`/notes/lesson/${lessonId}`)
    currentNote.value = data
    return data
  }

  async function saveNote(lessonId: number, content: string) {
    if (!content.trim()) return null
    saving.value = true
    try {
      const data = await request.post<unknown, LessonNote>('/notes', {
        lesson_id: lessonId,
        content: content.trim()
      })
      currentNote.value = data
      return data
    } finally {
      saving.value = false
    }
  }

  async function updateNote(noteId: number, content: string) {
    saving.value = true
    try {
      const data = await request.put<unknown, LessonNote>(`/notes/${noteId}`, {
        content: content.trim()
      })
      currentNote.value = data
      return data
    } finally {
      saving.value = false
    }
  }

  async function deleteNote(noteId: number) {
    await request.delete(`/notes/${noteId}`)
    if (currentNote.value?.id === noteId) {
      currentNote.value = null
    }
  }

  async function fetchNotesByCourse(courseId: number) {
    courseNotes.value = await request.get<unknown, NoteWithLesson[]>(`/notes/course/${courseId}`)
    return courseNotes.value
  }

  async function fetchGroupedNotes() {
    groupedNotes.value = await request.get<unknown, NoteByCourseGroup[]>('/notes/grouped')
    return groupedNotes.value
  }

  return {
    currentNote,
    courseNotes,
    groupedNotes,
    saving,
    fetchNoteByLesson,
    saveNote,
    updateNote,
    deleteNote,
    fetchNotesByCourse,
    fetchGroupedNotes
  }
})
