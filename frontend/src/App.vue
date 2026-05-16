<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from './stores/user'

const router = useRouter()
const userStore = useUserStore()

const menuItems = [
  { index: '/', label: '首页', icon: 'home' },
  { index: '/resume', label: '简历管理', icon: 'resume' },
  { index: '/interview', label: '面试练习', icon: 'interview' },
  { index: '/questions', label: '题库管理', icon: 'questions' },
  { index: '/delivery', label: '投递记录', icon: 'delivery' },
]

const icons = {
  home: '<path d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-4 0a1 1 0 01-1-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 01-1 1"/>',
  resume: '<path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>',
  interview: '<path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/>',
  questions: '<path d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>',
  delivery: '<path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"/>',
}
</script>

<template>
  <el-container style="height: 100vh">
    <el-aside width="220px" class="sidebar">
      <!-- Logo -->
      <div class="sidebar-logo">
        <div class="logo-icon">
          <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#6366f1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 2a7 7 0 017 7c0 2.38-1.19 4.47-3 5.74V17a2 2 0 01-2 2h-4a2 2 0 01-2-2v-2.26C6.19 13.47 5 11.38 5 9a7 7 0 017-7z"/>
            <line x1="10" y1="22" x2="14" y2="22"/>
          </svg>
        </div>
        <div class="logo-text">
          <span class="logo-title">Interview</span>
          <span class="logo-sub">Copilot</span>
        </div>
      </div>

      <!-- 导航菜单 -->
      <el-menu
        :default-active="router.currentRoute.value.path"
        class="sidebar-menu"
        router
      >
        <el-menu-item
          v-for="item in menuItems"
          :key="item.index"
          :index="item.index"
          class="sidebar-item"
        >
          <div class="menu-icon">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" v-html="icons[item.icon]" />
          </div>
          <template #title>{{ item.label }}</template>
        </el-menu-item>
      </el-menu>

      <!-- 底部用户信息 -->
      <div class="sidebar-footer" v-if="userStore.currentUserId">
        <div class="user-avatar">{{ userStore.currentUserId.charAt(0).toUpperCase() }}</div>
        <div class="user-info">
          <div class="user-name">{{ userStore.currentUserId }}</div>
          <div class="user-role">求职者</div>
        </div>
      </div>
    </el-aside>

    <el-main class="main-content">
      <router-view />
    </el-main>
  </el-container>
</template>

<style>
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: #f5f7fa;
}
</style>

<style scoped>
/* ===== 侧边栏 ===== */
.sidebar {
  background: #fff;
  border-right: 1px solid #f0f0f5;
  box-shadow: 2px 0 12px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* Logo */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 20px 16px;
  border-bottom: 1px solid #f5f5fa;
}

.logo-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.logo-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.logo-title {
  font-size: 15px;
  font-weight: 700;
  color: #1e1b4b;
  letter-spacing: 0.5px;
}

.logo-sub {
  font-size: 11px;
  color: #818cf8;
  font-weight: 500;
  letter-spacing: 1px;
}

/* 菜单 */
.sidebar-menu {
  flex: 1;
  border-right: none;
  padding: 8px 12px;
}

.sidebar-item {
  border-radius: 8px !important;
  margin-bottom: 4px;
  height: 42px !important;
  line-height: 42px !important;
  transition: all 0.2s;
}

.sidebar-item:hover {
  background: #f5f7ff !important;
}

.sidebar-item.is-active {
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%) !important;
  color: #4f46e5 !important;
  font-weight: 600;
}

.sidebar-item.is-active .menu-icon {
  color: #6366f1;
}

.menu-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  margin-right: 4px;
  color: #94a3b8;
  transition: color 0.2s;
}

.sidebar-item:hover .menu-icon,
.sidebar-item.is-active .menu-icon {
  color: #6366f1;
}

/* 底部用户 */
.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid #f5f5fa;
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, #818cf8 0%, #6366f1 100%);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
}

.user-info {
  overflow: hidden;
}

.user-name {
  font-size: 13px;
  font-weight: 600;
  color: #1e1b4b;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 11px;
  color: #94a3b8;
}

/* ===== 主内容区 ===== */
.main-content {
  padding: 24px;
  background: #f5f7fa;
  overflow-y: auto;
}
</style>
