// Axios 通用封装
import axios from 'axios'
import { ElMessage } from 'element-plus'

const service = axios.create({
  baseURL: '/api',
  timeout: 120 * 1000, // 大模型调用可能较慢
})

service.interceptors.response.use(
  (resp) => {
    const data = resp.data
    if (!data) return data
    // 后端统一约定 {code:0, msg, data}
    if (data.code === 0) return data.data
    ElMessage.error(data.msg || '请求失败')
    return Promise.reject(new Error(data.msg || '请求失败'))
  },
  (err) => {
    const msg = err?.response?.data?.msg || err.message || '网络异常'
    ElMessage.error(msg)
    return Promise.reject(err)
  },
)

export default service
