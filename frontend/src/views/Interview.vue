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

function resetInterview() {
  finished.value = false
  session.value = null
  report.value = ''
  history.value = []
  result.value = null
}
</script>

<template>
  <div>
    <h2>面试练习</h2>

    <!-- 配置阶段 -->
    <el-card v-if="!session && !finished" style="max-width: 500px" v-loading="loading">
      <template #header>开始面试</template>
      <el-form label-width="100px">
        <el-form-item label="题目数量">
          <el-input-number v-model="numQuestions" :min="1" :max="20" />
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="difficulty">
            <el-option label="简单" value="easy" />
            <el-option label="中等" value="medium" />
            <el-option label="困难" value="hard" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="startInterview">开始</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 答题阶段 -->
    <el-card v-if="session" style="margin-top: 20px">
      <template #header>
        第 {{ session.current_index + 1 }} / {{ session.total }} 题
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
    <el-card v-if="history.length" style="margin-top: 20px">
      <template #header>答题记录</template>
      <div v-for="(h, i) in history" :key="i" style="margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid #eee">
        <div style="font-weight: bold; margin-bottom: 4px">第 {{ i + 1 }} 题</div>
        <MdPreview :modelValue="h.question" style="margin-bottom: 8px" />
        <div style="color: #606266">回答: {{ h.answer }}</div>
        <div style="margin-top: 8px">
          <el-tag :type="h.score >= 7 ? 'success' : h.score >= 4 ? 'warning' : 'danger'">{{ h.score }}/10</el-tag>
        </div>
        <MdPreview :modelValue="h.feedback" style="margin-top: 4px" />
      </div>
    </el-card>

    <!-- 报告 -->
    <el-card v-if="finished" style="margin-top: 20px">
      <template #header>
        综合报告
        <el-tag v-if="streaming" type="info" style="margin-left: 8px">生成中...</el-tag>
      </template>
      <MdPreview :modelValue="report" />
      <el-button @click="resetInterview" style="margin-top: 16px" :disabled="streaming">再练一次</el-button>
    </el-card>
  </div>
</template>
