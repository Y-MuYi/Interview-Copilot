<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const store = useUserStore()
const router = useRouter()
const newUserId = ref('')

onMounted(() => store.fetchUsers())

async function createUser() {
  if (!newUserId.value.trim()) return
  try {
    await store.createUser(newUserId.value.trim())
    newUserId.value = ''
    ElMessage.success('用户创建成功')
  } catch (e) {
    ElMessage.error(e.message)
  }
}

function selectUser(uid) {
  store.setCurrent(uid)
  ElMessage.success(`已切换到用户: ${uid}`)
}
</script>

<template>
  <div>
    <h2>欢迎使用 Interview Copilot</h2>
    <p style="color: #909399">请选择用户或创建新用户开始使用</p>

    <el-card style="max-width: 500px; margin-top: 20px">
      <template #header>
        <span>用户管理</span>
      </template>

      <div style="margin-bottom: 16px">
        <el-input v-model="newUserId" placeholder="输入新用户 ID（如姓名拼音）" style="width: 300px">
          <template #append>
            <el-button @click="createUser">创建</el-button>
          </template>
        </el-input>
      </div>

      <div v-if="store.users.length">
        <div style="margin-bottom: 8px; color: #606266">已有用户：</div>
        <el-button
          v-for="uid in store.users"
          :key="uid"
          :type="store.currentUserId === uid ? 'primary' : 'default'"
          @click="selectUser(uid)"
          style="margin: 4px"
        >
          {{ uid }}
        </el-button>
      </div>
      <div v-else style="color: #c0c4cc">暂无用户，请先创建</div>
    </el-card>
  </div>
</template>
