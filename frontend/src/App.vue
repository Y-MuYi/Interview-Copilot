<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from './stores/user'

const router = useRouter()
const userStore = useUserStore()

const menuItems = [
  { index: '/', label: '首页', icon: '🏠' },
  { index: '/resume', label: '简历管理', icon: '📄' },
  { index: '/interview', label: '面试练习', icon: '🎯' },
  { index: '/questions', label: '题库管理', icon: '📚' },
  { index: '/delivery', label: '投递记录', icon: '📋' },
]
</script>

<template>
  <el-container style="height: 100vh">
    <el-aside width="200px" style="background: #304156">
      <div style="padding: 20px; color: #fff; font-size: 18px; font-weight: bold; text-align: center">
        Interview Copilot
      </div>
      <el-menu
        :default-active="router.currentRoute.value.path"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        router
      >
        <el-menu-item v-for="item in menuItems" :key="item.index" :index="item.index">
          <span>{{ item.icon }}</span>
          <template #title>{{ item.label }}</template>
        </el-menu-item>
      </el-menu>
      <div v-if="userStore.currentUserId" style="padding: 12px; color: #909399; font-size: 12px; text-align: center">
        当前用户: {{ userStore.currentUserId }}
      </div>
    </el-aside>
    <el-main style="padding: 20px">
      <router-view />
    </el-main>
  </el-container>
</template>

<style>
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
</style>
