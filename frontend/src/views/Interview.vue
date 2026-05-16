<script setup>
import { ref } from 'vue'
import { useUserStore } from '../stores/user'
import request from '../api/request'
import { ElMessage } from 'element-plus'
import { MdPreview } from 'md-editor-v3'
import 'md-editor-v3/lib/style.css'

const store = useUserStore()
const loading = ref(false)
const streaming = ref(false)

// 配置
const numQuestions = ref(5)
const difficulty = ref('medium')

// 会话状态
const session = ref(null)
const answer = ref('')
const result = ref(null)
const report = ref('')
const finished = ref(false)
const history = ref([])

// 流式反馈
const currentFeedback = ref('')
const currentScore = ref(null)
const historyExpanded = ref([])

async function startInterview() {
  if (!store.currentUserId) return ElMessage.warning('请先在首页选择用户')

  loading.value = true
  session.value = null
  report.value = ''
  finished.value = false
  history.value = []
  try {
    const { data } = await request.post('/interviews/start', {
      user_id: store.currentUserId,
      num_questions: numQuestions.value,
      difficulty: difficulty.value,
    })
    if (data.error) throw new Error(data.error)
    session.value = data
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

async function submitAnswer() {
  if (!answer.value.trim()) return ElMessage.warning('请输入回答')
  if (!session.value) return

  streaming.value = true
  result.value = null
  currentFeedback.value = ''
  currentScore.value = null
  const questionText = session.value.question
  const answerText = answer.value

  try {
    const res = await fetch(`/api/interviews/${session.value.session_id}/answer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answer: answerText }),
    })
    if (!res.ok) throw new Error('请求失败')

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    let feedback = ''
    let score = 5
    let reportText = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })

      const lines = buffer.split('\n')
      buffer = lines.pop()

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        try {
          const payload = JSON.parse(line.slice(6))

          if (payload.chunk) {
            feedback += payload.chunk
            currentFeedback.value = feedback
          }

          if (payload.score !== undefined && !payload.done) {
            score = payload.score
            currentScore.value = score
            session.value.current_index++
            session.value.question = payload.next_question
            session.value.answer_points = payload.next_answer_points || ''
          }

          if (payload.report_chunk) {
            reportText += payload.report_chunk
            report.value = reportText
          }

          if (payload.done) {
            score = payload.score
            currentScore.value = score
            finished.value = true
            session.value = null
          }
        } catch {}
      }
    }

    history.value.push({
      question: questionText,
      answer: answerText,
      score,
      feedback,
    })

    if (!finished.value) {
      result.value = { score, feedback }
    }
    answer.value = ''
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    streaming.value = false
  }
}

function downloadReport() {
  let md = '# 面试练习报告\n\n'
  md += `共 ${history.value.length} 题\n\n`
  md += '---\n\n'
  for (let i = 0; i < history.value.length; i++) {
    const h = history.value[i]
    md += `## 第 ${i + 1} 题\n\n`
    md += `**题目：**${h.question}\n\n`
    md += `**回答：**${h.answer}\n\n`
    md += `**评分：**${h.score}/10\n\n`
    md += `${h.feedback}\n\n---\n\n`
  }
  md += '## 综合报告\n\n'
  md += report.value

  const blob = new Blob([md], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `面试报告_${new Date().toISOString().slice(0, 10)}.md`
  a.click()
  URL.revokeObjectURL(url)
}

function resetInterview() {
  finished.value = false
  session.value = null
  report.value = ''
  history.value = []
  historyExpanded.value = []
  result.value = null
}
</script>

<template>
  <div class="interview-page">

    <!-- 配置阶段 -->
    <template v-if="!session && !finished">
      <!-- 顶部区域 -->
      <div class="hero-section">
        <div class="hero-left">
          <h1 class="hero-title">今天状态如何？</h1>
          <p class="hero-subtitle">准备好征服面试了吗？</p>
          <p class="hero-desc">AI 面试官随时待命，为你提供专业模拟训练</p>
        </div>
        <div class="hero-right">
          <svg class="deco-pattern" viewBox="0 0 320 160" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="240" cy="50" r="45" fill="#e0e7ff" opacity="0.6" />
            <circle cx="280" cy="110" r="30" fill="#c7d2fe" opacity="0.5" />
            <circle cx="160" cy="120" r="18" fill="#ddd6fe" opacity="0.4" />
            <circle cx="130" cy="45" r="6" fill="#a5b4fc" opacity="0.4" />
            <circle cx="300" cy="35" r="4" fill="#818cf8" opacity="0.25" />
            <circle cx="200" cy="30" r="5" fill="#c4b5fd" opacity="0.35" />
            <path d="M 170 15 A 16 16 0 0 1 202 15" fill="#e0e7ff" opacity="0.45" />
            <rect x="110" cy="80" width="10" height="10" rx="2" fill="#a5b4fc" opacity="0.3" transform="rotate(30 115 85)" />
            <circle cx="150" cy="90" r="14" stroke="#c4b5fd" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.3" />
          </svg>
        </div>
      </div>

      <!-- 开始面板 -->
      <div class="start-panel">
        <el-card class="start-card" v-loading="loading">
          <template #header>
            <div class="start-card-header">
              <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#6366f1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <polygon points="5 3 19 12 5 21 5 3" />
              </svg>
              <span>面试配置</span>
            </div>
          </template>
          <el-form label-width="80px" class="start-form">
            <el-form-item label="题目数量">
              <el-input-number v-model="numQuestions" :min="1" :max="20" size="large" />
            </el-form-item>
            <el-form-item label="难度">
              <el-radio-group v-model="difficulty" size="large">
                <el-radio-button label="easy">简单</el-radio-button>
                <el-radio-button label="medium">中等</el-radio-button>
                <el-radio-button label="hard">困难</el-radio-button>
              </el-radio-group>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" size="large" @click="startInterview" class="start-btn">
                开始面试
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
    </template>

    <!-- 答题阶段 -->
    <el-card v-if="session" class="question-card">
      <template #header>
        <div class="question-header">
          <span class="question-index">第 {{ session.current_index + 1 }} / {{ session.total }} 题</span>
          <el-progress
            :percentage="Math.round((session.current_index / session.total) * 100)"
            :stroke-width="6"
            :show-text="false"
            style="flex: 1; margin-left: 16px"
          />
        </div>
      </template>
      <MdPreview :modelValue="session.question" style="margin-bottom: 16px" />
      <el-input v-model="answer" type="textarea" :rows="6" placeholder="输入你的回答..." :disabled="streaming" />
      <el-button type="primary" @click="submitAnswer" style="margin-top: 12px" :loading="streaming" :disabled="streaming">
        提交回答
      </el-button>

      <!-- 流式评分中 -->
      <div v-if="streaming && currentFeedback" style="margin-top: 16px">
        <el-tag v-if="currentScore !== null" :type="currentScore >= 7 ? 'success' : currentScore >= 4 ? 'warning' : 'danger'" style="margin-bottom: 8px">
          评分: {{ currentScore }}/10
        </el-tag>
        <el-skeleton v-if="currentScore === null" :rows="1" animated style="width: 120px; margin-bottom: 8px" />
        <MdPreview :modelValue="currentFeedback" />
      </div>

      <!-- 评分完成 -->
      <div v-if="result" style="margin-top: 16px">
        <el-alert :title="`评分: ${result.score}/10`" :type="result.score >= 7 ? 'success' : result.score >= 4 ? 'warning' : 'error'" show-icon :closable="false" />
        <MdPreview :modelValue="result.feedback" style="margin-top: 8px" />
      </div>
    </el-card>

    <!-- 历史记录 -->
    <el-card v-if="history.length" class="history-card">
      <el-collapse v-model="historyExpanded">
        <el-collapse-item :title="`答题记录 (${history.length} 题)`" name="history">
          <div v-for="(h, i) in history" :key="i" class="history-item">
            <div class="history-item-header">
              <span class="history-index">第 {{ i + 1 }} 题</span>
              <el-tag :type="h.score >= 7 ? 'success' : h.score >= 4 ? 'warning' : 'danger'" size="small">{{ h.score }}/10</el-tag>
            </div>
            <MdPreview :modelValue="h.question" style="margin-bottom: 8px" />
            <div class="history-answer">回答: {{ h.answer }}</div>
            <MdPreview :modelValue="h.feedback" style="margin-top: 4px" />
          </div>
        </el-collapse-item>
      </el-collapse>
    </el-card>

    <!-- 报告 -->
    <el-card v-if="finished" class="report-card">
      <template #header>
        <div class="report-header">
          <span>综合报告</span>
          <el-tag v-if="streaming" type="info" size="small">生成中...</el-tag>
        </div>
      </template>
      <MdPreview :modelValue="report" />
      <div style="margin-top: 16px; display: flex; gap: 8px">
        <el-button @click="downloadReport" type="success" :disabled="streaming">导出报告 (.md)</el-button>
        <el-button @click="resetInterview" :disabled="streaming">再练一次</el-button>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.interview-page {
  max-width: 900px;
  margin: 0 auto;
}

/* ===== Hero 区域 ===== */
.hero-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(135deg, #f5f3ff 0%, #ede9fe 40%, #e0e7ff 100%);
  border-radius: 16px;
  padding: 32px 36px;
  margin-bottom: 28px;
  overflow: hidden;
}

.hero-left {
  flex-shrink: 0;
  z-index: 1;
}

.hero-title {
  font-size: 24px;
  font-weight: 700;
  color: #1e1b4b;
  margin: 0 0 6px;
}

.hero-subtitle {
  font-size: 17px;
  color: #4f46e5;
  margin: 0 0 8px;
  font-weight: 600;
}

.hero-desc {
  font-size: 13px;
  color: #6366f1;
  margin: 0;
  opacity: 0.7;
}

.hero-right {
  flex: 1;
  min-width: 0;
  height: 120px;
}

.deco-pattern {
  width: 100%;
  height: 100%;
}

/* ===== 开始面板 ===== */
.start-panel {
  display: flex;
  justify-content: center;
  margin-bottom: 32px;
}

.start-card {
  width: 100%;
  max-width: 480px;
  border-radius: 12px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.08);
  border: none;
  transition: box-shadow 0.3s;
}

.start-card:hover {
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
}

.start-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
}

.start-form {
  padding: 8px 0;
}

.start-btn {
  width: 100%;
  font-size: 16px;
  letter-spacing: 2px;
}

/* ===== 答题卡片 ===== */
.question-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  border: none;
  margin-bottom: 20px;
}

.question-header {
  display: flex;
  align-items: center;
}

.question-index {
  font-weight: 600;
  white-space: nowrap;
  color: #6366f1;
}

/* ===== 历史记录 ===== */
.history-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  border: none;
  margin-bottom: 20px;
}

.history-item {
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f5;
}

.history-item:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.history-item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.history-index {
  font-weight: 600;
  color: #6366f1;
  font-size: 14px;
}

.history-answer {
  color: #606266;
  font-size: 14px;
  padding: 8px 12px;
  background: #f8f9fc;
  border-radius: 8px;
  margin-top: 8px;
}

/* ===== 报告 ===== */
.report-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  border: none;
}

.report-header {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
