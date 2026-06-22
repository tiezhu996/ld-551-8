<template>
  <section class="page learn-page">
    <LessonPlayer :lesson="selectedLesson" @complete="complete" />
    <aside class="learn-side">
      <ProgressIndicator :percentage="progress?.progress || 0" type="circle" label="学习进度" />
      <ChapterTree :chapters="chapters" @select-lesson="selectLesson" />
      <div class="note-block">
        <div class="note-header">
          <h3>学习笔记</h3>
          <span v-if="currentNote" class="note-tip">已永久保存</span>
          <span v-if="saving" class="saving-tip">保存中...</span>
        </div>
        <el-input
          v-model="note"
          type="textarea"
          :rows="8"
          placeholder="在这里记录你的学习笔记，自动保存，永久保留，只有你自己可见..."
          @blur="handleSave"
        />
        <div class="note-meta" v-if="currentNote">
          <span>上次更新: {{ formatTime(currentNote.updated_at) }}</span>
        </div>
      </div>
    </aside>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import ChapterTree from '@/components/ChapterTree.vue'
import LessonPlayer from '@/components/LessonPlayer.vue'
import ProgressIndicator from '@/components/ProgressIndicator.vue'
import { useCourseStore } from '@/stores/courseStore'
import { useEnrollmentStore } from '@/stores/enrollmentStore'
import { useNoteStore } from '@/stores/noteStore'
import type { Lesson } from '@/types/lesson'

const route = useRoute()
const courseStore = useCourseStore()
const enrollmentStore = useEnrollmentStore()
const noteStore = useNoteStore()
const selectedLesson = ref<Lesson | null>(null)
const note = ref('')
const chapters = computed(() => courseStore.chapters)
const progress = computed(() => enrollmentStore.progress)
const currentNote = computed(() => noteStore.currentNote)
const saving = computed(() => noteStore.saving)
const hasFetched = ref(false)

let saveTimer: ReturnType<typeof setTimeout> | null = null

function formatTime(iso: string) {
  const d = new Date(iso)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

async function complete(score?: number) {
  if (selectedLesson.value) await enrollmentStore.completeLesson(selectedLesson.value.id, score)
}

async function selectLesson(lesson: Lesson) {
  await handleSave()
  selectedLesson.value = lesson
  hasFetched.value = false
  note.value = ''
  await loadNote()
}

async function loadNote() {
  if (!selectedLesson.value) return
  const existing = await noteStore.fetchNoteByLesson(selectedLesson.value.id)
  if (existing) {
    note.value = existing.content
  }
  hasFetched.value = true
}

async function handleSave() {
  if (!selectedLesson.value) return
  if (note.value.trim() === currentNote.value?.content) return
  if (saveTimer) {
    clearTimeout(saveTimer)
  }
  saveTimer = setTimeout(async () => {
    try {
      if (currentNote.value) {
        await noteStore.updateNote(currentNote.value.id, note.value)
      } else {
        if (!note.value.trim()) return
        await noteStore.saveNote(selectedLesson.value!.id, note.value)
      }
      ElMessage.success('笔记已保存')
    } catch (e) {
      // error handled by interceptor
    }
  }, 300)
}

watch(note, () => {
  if (!hasFetched.value) return
  handleSave()
})

onMounted(async () => {
  const courseId = Number(route.params.courseId)
  await courseStore.fetchCourse(courseId)
  selectedLesson.value = courseStore.chapters[0]?.lessons[0] || null
  await enrollmentStore.fetchProgress(courseId)
  await loadNote()
})
</script>

<style scoped>
.learn-page {
  display: grid;
  grid-template-columns: minmax(0, 7fr) minmax(300px, 3fr);
  gap: 20px;
}

.learn-side {
  display: grid;
  gap: 16px;
  align-content: start;
}

.note-block {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 16px;
}

.note-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.note-header h3 {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.note-tip {
  font-size: 12px;
  color: #10b981;
}

.saving-tip {
  font-size: 12px;
  color: #6b7280;
}

.note-meta {
  margin-top: 8px;
  font-size: 12px;
  color: #6b7280;
}
</style>
