<script setup>
import { ref, onMounted } from 'vue'
import request from '../api/request'
import { ElMessage } from 'element-plus'

const questions = ref([])
const total = ref(0)
const loading = ref(false)
const importFile = ref(null)

onMounted(async () => {
  loading.value = true
  try {
    const { data } = await request.get('/questions')
    questions.value = data.questions
    total.value = data.total
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
})

async function importQuestions() {
  if (!importFile.value) return ElMessage.warning('请选择文件')
  loading.value = true
  try {
    const formData = new FormData()
    formData.append('file', importFile.value)
    const { data } = await request.post('/questions/import', formData)
    if (data.error) throw new Error(data.error)
    ElMessage.success(`解析 ${data.parsed} 道，新增 ${data.added} 道，跳过 ${data.skipped} 道`)
    const res = await request.get('/questions')
    questions.value = res.data.questions
    total.value = res.data.total
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

function handleFileChange(file) {
  importFile.value = file.raw
}
</script>

<template>
  <div v-loading="loading">
    <h2>题库管理</h2>

    <el-card style="margin-bottom: 20px">
      <template #header>导入题目</template>
      <el-upload :auto-upload="false" :on-change="handleFileChange" accept=".json,.csv,.txt" :limit="1">
        <el-button>选择文件 (.json / .csv / .txt)</el-button>
      </el-upload>
      <el-button type="primary" @click="importQuestions" style="margin-top: 12px">导入</el-button>
    </el-card>

    <el-card>
      <template #header>题库列表 (共 {{ total }} 题)</template>
      <el-table :data="questions" stripe style="width: 100%">
        <el-table-column type="index" width="60" />
        <el-table-column prop="question" label="题目" show-overflow-tooltip />
        <el-table-column prop="tags" label="标签" width="200">
          <template #default="{ row }">
            <el-tag v-for="t in (typeof row.tags === 'string' ? row.tags.split(',') : row.tags || [])" :key="t" size="small" style="margin: 2px">{{ t }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="80" />
      </el-table>
    </el-card>
  </div>
</template>
