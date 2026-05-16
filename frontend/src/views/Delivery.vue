<script setup>
import { ref, onMounted, watch } from 'vue'
import { useUserStore } from '../stores/user'
import request from '../api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const store = useUserStore()
const loading = ref(false)
const records = ref([])
const stats = ref(null)
const statusFilter = ref('')

const statuses = ['未投递', '已投递', '测评', '笔试', '一面', '二面', '三面', '终面', 'offer', '已终止']

// 新增表单
const showAdd = ref(false)
const addForm = ref({ company_name: '', status: '已投递', job_url: '', apply_date: '' })

// 编辑表单
const showEdit = ref(false)
const editForm = ref({})

async function fetchRecords() {
  if (!store.currentUserId) return
  loading.value = true
  try {
    const params = statusFilter.value ? { status: statusFilter.value } : {}
    const { data } = await request.get(`/delivery/${store.currentUserId}`, { params })
    records.value = data.records
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}

async function fetchStats() {
  if (!store.currentUserId) return
  try {
    const { data } = await request.get(`/delivery/${store.currentUserId}/stats`)
    stats.value = data
  } catch (e) {
    /* ignore */
  }
}

onMounted(() => {
  if (store.currentUserId) { fetchRecords(); fetchStats() }
})

watch(() => store.currentUserId, () => {
  if (store.currentUserId) { fetchRecords(); fetchStats() }
})

async function addRecord() {
  if (!addForm.value.company_name.trim()) return ElMessage.warning('公司名称不能为空')
  try {
    await request.post(`/delivery/${store.currentUserId}`, addForm.value)
    ElMessage.success('添加成功')
    showAdd.value = false
    addForm.value = { company_name: '', status: '已投递', job_url: '', apply_date: '' }
    fetchRecords()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

function openEdit(r) {
  editForm.value = { ...r }
  showEdit.value = true
}

async function updateRecord() {
  const { id, company_name, status, job_url, apply_date } = editForm.value
  try {
    await request.put(`/delivery/${store.currentUserId}/${id}`, { company_name, status, job_url, apply_date })
    ElMessage.success('更新成功')
    showEdit.value = false
    fetchRecords()
    fetchStats()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function deleteRecord(rid) {
  await ElMessageBox.confirm('确认删除该记录？', '提示', { type: 'warning' })
  try {
    await request.delete(`/delivery/${store.currentUserId}/${rid}`)
    ElMessage.success('删除成功')
    fetchRecords()
    fetchStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message)
  }
}
</script>

<template>
  <div v-loading="loading">
    <h2>投递记录</h2>

    <!-- 统计 -->
    <el-card v-if="stats" style="margin-bottom: 20px">
      <template #header>统计概览 (共 {{ stats.total }} 条)</template>
      <div style="display: flex; flex-wrap: wrap; gap: 12px">
        <el-tag v-for="(count, status) in stats.by_status" :key="status" size="large">
          {{ status }}: {{ count }}
        </el-tag>
      </div>
    </el-card>

    <!-- 操作栏 -->
    <div style="margin-bottom: 16px; display: flex; gap: 12px; align-items: center">
      <el-select v-model="statusFilter" placeholder="筛选状态" clearable @change="fetchRecords" style="width: 150px">
        <el-option v-for="s in statuses" :key="s" :label="s" :value="s" />
      </el-select>
      <el-button type="primary" @click="showAdd = true">新增记录</el-button>
    </div>

    <!-- 表格 -->
    <el-table :data="records" stripe>
      <el-table-column prop="id" label="序号" width="70" />
      <el-table-column prop="company_name" label="公司名称" />
      <el-table-column prop="status" label="状态" width="100" />
      <el-table-column prop="job_url" label="投递网址" show-overflow-tooltip />
      <el-table-column prop="apply_date" label="投递日期" width="120" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteRecord(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增弹窗 -->
    <el-dialog v-model="showAdd" title="新增记录" width="500px">
      <el-form :model="addForm" label-width="100px">
        <el-form-item label="公司名称"><el-input v-model="addForm.company_name" /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="addForm.status">
            <el-option v-for="s in statuses" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
        <el-form-item label="投递网址"><el-input v-model="addForm.job_url" /></el-form-item>
        <el-form-item label="投递日期"><el-input v-model="addForm.apply_date" placeholder="YYYY-MM-DD" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAdd = false">取消</el-button>
        <el-button type="primary" @click="addRecord">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="showEdit" title="修改记录" width="500px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="公司名称"><el-input v-model="editForm.company_name" /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.status">
            <el-option v-for="s in statuses" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
        <el-form-item label="投递网址"><el-input v-model="editForm.job_url" /></el-form-item>
        <el-form-item label="投递日期"><el-input v-model="editForm.apply_date" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="updateRecord">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
