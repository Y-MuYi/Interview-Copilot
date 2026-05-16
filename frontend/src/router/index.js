import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
  { path: '/resume', name: 'Resume', component: () => import('../views/Resume.vue') },
  { path: '/interview', name: 'Interview', component: () => import('../views/Interview.vue') },
  { path: '/questions', name: 'Questions', component: () => import('../views/Questions.vue') },
  { path: '/delivery', name: 'Delivery', component: () => import('../views/Delivery.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
