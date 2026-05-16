import { defineStore } from 'pinia'
import { ref } from 'vue'
import request from '../api/request'

export const useUserStore = defineStore('user', () => {
  const users = ref([])
  const currentUserId = ref('')

  async function fetchUsers() {
    const { data } = await request.get('/users')
    users.value = data
  }

  async function createUser(userId) {
    const { data } = await request.post('/users', { user_id: userId })
    if (data.error) throw new Error(data.error)
    await fetchUsers()
    currentUserId.value = userId
  }

  function setCurrent(userId) {
    currentUserId.value = userId
  }

  return { users, currentUserId, fetchUsers, createUser, setCurrent }
})
