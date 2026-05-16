import axios from 'axios'

const request = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export default request
