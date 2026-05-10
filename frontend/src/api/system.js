// 系统状态相关接口
import request from './request'

export const getSystemInfo = () => request.get('/system/info')
export const getSystemStats = () => request.get('/system/stats')
export const getHealth = () => request.get('/health')
