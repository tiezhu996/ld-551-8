<template>
  <section class="page">
    <div class="page-title">
      <h1>学习仪表盘</h1>
    </div>
    <div class="stats">
      <el-statistic title="已注册课程" :value="enrollments.length" />
      <el-statistic title="总学习进度" :value="averageProgress" suffix="%" />
      <el-statistic title="已完成课程" :value="completedCount" />
      <el-statistic title="笔记总数" :value="totalNoteCount" />
    </div>

    <el-tabs v-model="activeTab" class="dashboard-tabs">
      <el-tab-pane label="我的课程" name="courses">
        <div class="grid">
          <CourseCard v-for="item in enrollments" :key="item.id" :course="item.course!" :progress="item.progress" />
        </div>
      </el-tab-pane>

      <el-tab-pane label="我的笔记" name="notes">
        <div v-if="loadingNotes" class="empty-state">
          <el-icon class="empty-icon"><Loading /></el-icon>
          <p>加载中...</p>
        </div>
        <div v-else-if="groupedNotes.length === 0" class="empty-state">
          <el-icon class="empty-icon"><Document /></el-icon>
          <p>暂无笔记，去课程学习页面记录吧～</p>
        </div>
        <div v-else class="notes-groups">
          <el-collapse v-model="activeCollapse">
            <el-collapse-item
              v-for="group in groupedNotes"
              :key="group.course_id"
              :name="String(group.course_id)"
            >
              <template #title>
                <div class="group-title">
                  <div class="course-info">
                    <img v-if="group.course?.cover_image" :src="group.course.cover_image" class="course-thumb" />
                    <div>
                      <div class="course-title">{{ group.course?.title || '未知课程' }}</div>
                      <div class="course-sub">{{ group.note_count }} 条笔记</div>
                    </div>
                  </div>
                  <el-tag v-if="group.course" :type="courseLevelTag(group.course.level)" size="small">
                    {{ courseLevelLabel[group.course.level as keyof typeof courseLevelLabel] }}
                  </el-tag>
                </div>
              </template>
              <div class="note-list">
                <div
                  v-for="noteItem in group.notes"
                  :key="noteItem.id"
                  class="note-card"
                >
                  <div class="note-card-header">
                    <span class="lesson-name">{{ noteItem.lesson?.title || '未知课时' }}</span>
                    <span class="note-time">{{ formatTime(noteItem.updated_at) }}</span>
                  </div>
                  <div class="note-content">{{ noteItem.content }}</div>
                  <div class="note-actions">
                    <el-button size="small" type="primary" link @click="goToLesson(group.course_id, noteItem.lesson_id)">
                      去学习
                    </el-button>
                  </div>
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>
      </el-tab-pane>
    </el-tabs>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import CourseCard from '@/components/CourseCard.vue'
import { useEnrollmentStore } from '@/stores/enrollmentStore'
import { useNoteStore } from '@/stores/noteStore'
import { Document, Loading } from '@element-plus/icons-vue'
import { courseLevelLabel } from '@/constants/enums'
import type { CourseLevel } from '@/constants/enums'

const router = useRouter()
const enrollmentStore = useEnrollmentStore()
const noteStore = useNoteStore()

const enrollments = computed(() => enrollmentStore.enrollments)
const groupedNotes = computed(() => noteStore.groupedNotes)
const loadingNotes = ref(false)
const activeTab = ref('courses')
const activeCollapse = ref<string[]>([])

const averageProgress = computed(() => {
  if (!enrollments.value.length) return 0
  return Math.round(enrollments.value.reduce((sum, item) => sum + item.progress, 0) / enrollments.value.length)
})
const completedCount = computed(() => enrollments.value.filter((item) => item.progress >= 100).length)
const totalNoteCount = computed(() => groupedNotes.value.reduce((sum, g) => sum + g.note_count, 0))

function formatTime(iso: string) {
  const d = new Date(iso)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

function courseLevelTag(level: string): 'success' | 'warning' | 'danger' | 'info' | '' {
  switch (level as CourseLevel) {
    case 'BEGINNER': return 'success'
    case 'INTERMEDIATE': return 'warning'
    case 'ADVANCED': return 'danger'
    default: return ''
  }
}

function goToLesson(courseId: number, lessonId?: number) {
  router.push(`/learn/${courseId}`)
}

async function loadNotes() {
  loadingNotes.value = true
  try {
    await noteStore.fetchGroupedNotes()
    if (groupedNotes.value.length > 0) {
      activeCollapse.value = [String(groupedNotes.value[0].course_id)]
    }
  } finally {
    loadingNotes.value = false
  }
}

onMounted(async () => {
  await enrollmentStore.fetchEnrollments()
  await loadNotes()
})
</script>

<style scoped>
.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stats :deep(.el-statistic) {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 18px;
}

.dashboard-tabs {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px 20px 20px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}

.empty-state {
  padding: 60px 20px;
  text-align: center;
  color: #6b7280;
}

.empty-icon {
  font-size: 48px;
  color: #d1d5db;
  margin-bottom: 12px;
}

.group-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex: 1;
  padding: 4px 0;
}

.course-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.course-thumb {
  width: 56px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
}

.course-title {
  font-size: 15px;
  font-weight: 600;
  color: #1f2937;
  line-height: 1.3;
}

.course-sub {
  font-size: 12px;
  color: #6b7280;
  margin-top: 2px;
}

.note-list {
  display: grid;
  gap: 12px;
  padding: 4px 0;
}

.note-card {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 14px 16px;
  background: #fafafa;
  transition: all 0.2s ease;
}

.note-card:hover {
  border-color: #6366f1;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.08);
}

.note-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.lesson-name {
  font-size: 13px;
  font-weight: 600;
  color: #4f46e5;
}

.note-time {
  font-size: 12px;
  color: #9ca3af;
}

.note-content {
  font-size: 13px;
  line-height: 1.7;
  color: #374151;
  white-space: pre-wrap;
  word-break: break-word;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.note-actions {
  margin-top: 8px;
  text-align: right;
}
</style>
