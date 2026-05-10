// 岗位匹配接口
import request from './request'

export const runMatch = (payload) => request.post('/match/run', payload)
export const fetchMatchHistory = () => request.get('/match/history')
