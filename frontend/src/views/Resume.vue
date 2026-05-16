<script setup>
import { ref, onMounted, watch } from 'vue'
import { useUserStore } from '../stores/user'
import request from '../api/request'
import { ElMessage } from 'element-plus'
import { MdPreview } from 'md-editor-v3'
import 'md-editor-v3/lib/style.css'

const store = useUserStore()
const loading = ref(false)
const streaming = ref(false)

// 简历列表
const resumes = ref([])
const selectedResumeId = ref('')

// 上传
const resumeFile = ref(null)

// 诊断结果
const report = ref('')
const skills = ref([])
const reportExpanded = ref([])

// JD 匹配
const jdText = ref('')
const jdReport = ref('')
const jdExpanded = ref([])

async function fetchResumes() {
  if (!store.currentUserId) return
  const { data } = await request.get(`/resumes/${store.currentUserId}`)
  resumes.value = data.resumes
}

onMounted(() => { if (store.currentUserId) fetchResumes() })
watch(() => store.currentUserId, () => { fetchResumes(); selectedResumeId.value = ''; report.value = ''; jdReport.value = '' })

async function uploadResume() {
  if (!store.currentUserId) return ElMessage.warning('请先在首页选择用户')
  if (!resumeFile.value) return ElMessage.warning('请选择 PDF 文件')
  loading.value = true
  try {
    const formData = new FormData()
    formData.append('file', resumeFile.value)
    const { data } = await request.post(`/resumes/upload?user_id=${store.currentUserId}`, formData)
    if (data.error) throw new Error(data.error)
    ElMessage.success(`上传成功: ${data.pdf_name} (${data.text_length} 字符)`)
    resumeFile.value = null
    await fetchResumes()
    selectedResumeId.value = data.resume_id
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

async function analyzeResume() {
  if (!selectedResumeId.value) return ElMessage.warning('请先选择一份简历')
  streaming.value = true
  report.value = ''
  skills.value = []
  reportExpanded.value = ['report']
  try {
    const res = await fetch(`/api/resumes/${store.currentUserId}/${selectedResumeId.value}/analyze`, { method: 'POST' })
    if (!res.ok) throw new Error('请求失败')
    const contentType = res.headers.get('content-type') || ''

    // 缓存命中，直接返回 JSON
    if (contentType.includes('application/json')) {
      const data = await res.json()
      if (data.error) throw new Error(data.error)
      report.value = data.report
      skills.value = data.skills || []
      streaming.value = false
      return
    }

    // 流式响应
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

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
            report.value += payload.chunk
          }
          if (payload.done) {
            skills.value = payload.skills || []
          }
        } catch {}
      }
    }
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    streaming.value = false
  }
}

async function jdMatch() {
  if (!selectedResumeId.value) return ElMessage.warning('请先选择一份简历')
  if (!jdText.value.trim()) return ElMessage.warning('请输入 JD 内容')
  streaming.value = true
  jdReport.value = ''
  jdExpanded.value = ['jd']
  try {
    const res = await fetch(`/api/resumes/${store.currentUserId}/${selectedResumeId.value}/jd-match`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jd_text: jdText.value }),
    })
    if (!res.ok) throw new Error('请求失败')

    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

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
            jdReport.value += payload.chunk
          }
        } catch {}
      }
    }
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    streaming.value = false
  }
}

function handleFileChange(file) {
  resumeFile.value = file.raw
}

function downloadReport() {
  if (!selectedResumeId.value) return ElMessage.warning('请先选择一份简历')
  const url = `/api/resumes/${store.currentUserId}/${selectedResumeId.value}/report/download`
  window.open(url, '_blank')
}

function clearJdText() {
  jdText.value = ''
  jdReport.value = ''
  jdExpanded.value = []
}

function selectResume(rid) {
  selectedResumeId.value = rid
  report.value = ''
  skills.value = []
  reportExpanded.value = []
  jdReport.value = ''
  jdExpanded.value = []
}
</script>

<template>
  <div>
    <h2>简历管理</h2>

    <!-- 上传 -->
    <el-card style="margin-bottom: 20px" v-loading="loading">
      <template #header>上传简历</template>
      <el-upload :auto-upload="false" :on-change="handleFileChange" accept=".pdf" :limit="1">
        <el-button type="primary">选择 PDF 文件</el-button>
      </el-upload>
      <el-button type="success" @click="uploadResume" style="margin-top: 12px">上传</el-button>
    </el-card>

    <!-- 简历列表 -->
    <el-card style="margin-bottom: 20px" v-if="resumes.length">
      <template #header>我的简历 ({{ resumes.length }} 份)</template>
      <el-radio-group v-model="selectedResumeId" @change="selectResume">
        <el-radio-button v-for="r in resumes" :key="r.resume_id" :value="r.resume_id">
          {{ r.pdf_name || r.resume_id }} ({{ r.text_length }} 字)
        </el-radio-button>
      </el-radio-group>
    </el-card>

    <!-- 功能标签页 -->
    <el-tabs type="border-card">
      <!-- 简历诊断 -->
      <el-tab-pane label="简历诊断">
        <el-button @click="analyzeResume" type="primary" :loading="streaming" :disabled="!selectedResumeId || streaming">
          {{ report ? '重新分析' : '开始分析' }}
        </el-button>
        <el-collapse v-if="report" v-model="reportExpanded" style="margin-top: 16px">
          <el-collapse-item title="诊断报告" name="report">
            <MdPreview :modelValue="report" />
            <div v-if="skills.length" style="margin-top: 12px">
              <el-tag v-for="s in skills" :key="s" style="margin: 4px">{{ s }}</el-tag>
            </div>
            <el-button @click="downloadReport" type="success" style="margin-top: 12px">
              下载诊断报告 (.md)
            </el-button>
          </el-collapse-item>
        </el-collapse>
      </el-tab-pane>

      <!-- 岗位匹配 -->
      <el-tab-pane label="岗位匹配分析">
        <el-input v-model="jdText" type="textarea" :rows="6" placeholder="粘贴岗位描述（JD）..." />
        <div style="margin-top: 12px; display: flex; gap: 8px">
          <el-button @click="jdMatch" type="primary" :loading="streaming" :disabled="!selectedResumeId || streaming || !jdText.trim()">
            开始匹配
          </el-button>
          <el-button @click="clearJdText" :disabled="!jdText && !jdReport">
            清除
          </el-button>
        </div>
        <el-collapse v-if="jdReport" v-model="jdExpanded" style="margin-top: 16px">
          <el-collapse-item title="匹配报告" name="jd">
            <MdPreview :modelValue="jdReport" />
          </el-collapse-item>
        </el-collapse>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>
