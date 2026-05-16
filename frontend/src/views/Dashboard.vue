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
  <div class="dashboard">
    <!-- 顶部装饰区域 -->
    <div class="hero-banner">
      <div class="hero-left">
        <h1 class="hero-title">欢迎使用 Interview Copilot</h1>
        <p class="hero-desc">请选择用户或创建新用户开始使用</p>
      </div>
      <div class="hero-right">
        <svg class="deco-pattern" viewBox="0 0 400 260" fill="none" xmlns="http://www.w3.org/2000/svg">
          <!-- 大圆 -->
          <circle cx="300" cy="80" r="60" fill="#e0e7ff" opacity="0.6" />
          <circle cx="340" cy="160" r="40" fill="#c7d2fe" opacity="0.5" />
          <circle cx="200" cy="200" r="25" fill="#ddd6fe" opacity="0.4" />
          <!-- 小圆点 -->
          <circle cx="160" cy="60" r="8" fill="#a5b4fc" opacity="0.5" />
          <circle cx="250" cy="40" r="6" fill="#c4b5fd" opacity="0.4" />
          <circle cx="370" cy="50" r="5" fill="#818cf8" opacity="0.3" />
          <circle cx="120" cy="140" r="4" fill="#a78bfa" opacity="0.35" />
          <circle cx="280" cy="220" r="7" fill="#93c5fd" opacity="0.3" />
          <circle cx="380" cy="120" r="3" fill="#818cf8" opacity="0.25" />
          <!-- 半圆 -->
          <path d="M 180 30 A 20 20 0 0 1 220 30" fill="#e0e7ff" opacity="0.5" />
          <path d="M 320 200 A 15 15 0 0 1 350 200" fill="#c4b5fd" opacity="0.4" />
          <!-- 小方块旋转 -->
          <rect x="100" y="90" width="12" height="12" rx="2" fill="#a5b4fc" opacity="0.3" transform="rotate(30 106 96)" />
          <rect x="350" y="40" width="10" height="10" rx="2" fill="#c7d2fe" opacity="0.35" transform="rotate(45 355 45)" />
          <!-- 十字 -->
          <g opacity="0.3">
            <line x1="230" y1="115" x2="230" y2="135" stroke="#a78bfa" stroke-width="2" stroke-linecap="round" />
            <line x1="220" y1="125" x2="240" y2="125" stroke="#a78bfa" stroke-width="2" stroke-linecap="round" />
          </g>
          <!-- 虚线环 -->
          <circle cx="150" cy="190" r="18" stroke="#c4b5fd" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.35" />
          <!-- 三角 -->
          <polygon points="360,180 370,200 350,200" fill="#ddd6fe" opacity="0.3" />
        </svg>
      </div>
    </div>

    <!-- 用户管理卡片 -->
    <el-card class="user-card">
      <template #header>
        <div class="card-header">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#6366f1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/>
            <circle cx="9" cy="7" r="4"/>
            <path d="M23 21v-2a4 4 0 00-3-3.87"/>
            <path d="M16 3.13a4 4 0 010 7.75"/>
          </svg>
          <span>用户管理</span>
        </div>
      </template>

      <div class="create-user">
        <el-input v-model="newUserId" placeholder="输入新用户 ID（如姓名拼音）" size="large" class="create-input">
          <template #append>
            <el-button @click="createUser" type="primary">创建</el-button>
          </template>
        </el-input>
      </div>

      <div v-if="store.users.length" class="user-list">
        <div class="user-list-label">已有用户</div>
        <div class="user-tags">
          <div
            v-for="uid in store.users"
            :key="uid"
            :class="['user-tag', { active: store.currentUserId === uid }]"
            @click="selectUser(uid)"
          >
            <div class="tag-avatar">{{ uid.charAt(0).toUpperCase() }}</div>
            <span>{{ uid }}</span>
          </div>
        </div>
      </div>
      <div v-else class="empty-users">
        <svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="#d1d5db" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/>
          <circle cx="9" cy="7" r="4"/>
          <line x1="19" y1="8" x2="19" y2="14"/>
          <line x1="22" y1="11" x2="16" y2="11"/>
        </svg>
        <span>暂无用户，请先创建</span>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.dashboard {
  max-width: 800px;
}

/* ===== Hero Banner ===== */
.hero-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(135deg, #f5f3ff 0%, #ede9fe 40%, #e0e7ff 100%);
  border-radius: 16px;
  padding: 32px 36px;
  margin-bottom: 24px;
  overflow: hidden;
  position: relative;
}

.hero-left {
  flex-shrink: 0;
  z-index: 1;
}

.hero-title {
  font-size: 24px;
  font-weight: 700;
  color: #1e1b4b;
  margin: 0 0 8px;
}

.hero-desc {
  font-size: 14px;
  color: #6366f1;
  margin: 0;
  opacity: 0.8;
}

.hero-right {
  flex: 1;
  min-width: 0;
  height: 160px;
  position: relative;
}

.deco-pattern {
  width: 100%;
  height: 100%;
}

/* ===== 用户卡片 ===== */
.user-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  border: none;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
}

.create-user {
  margin-bottom: 20px;
}

.create-input {
  max-width: 400px;
}

.user-list-label {
  font-size: 13px;
  color: #94a3b8;
  margin-bottom: 12px;
  font-weight: 500;
}

.user-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.user-tag {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  border-radius: 10px;
  border: 1px solid #e5e7eb;
  background: #fff;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 14px;
  color: #374151;
}

.user-tag:hover {
  border-color: #c7d2fe;
  background: #f5f3ff;
}

.user-tag.active {
  border-color: #818cf8;
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  color: #4f46e5;
  font-weight: 600;
}

.tag-avatar {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: linear-gradient(135deg, #a5b4fc 0%, #818cf8 100%);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 600;
  flex-shrink: 0;
}

.user-tag.active .tag-avatar {
  background: linear-gradient(135deg, #818cf8 0%, #6366f1 100%);
}

.empty-users {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px;
  color: #c0c4cc;
  font-size: 13px;
}
</style>
