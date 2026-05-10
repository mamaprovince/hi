// 实验评估接口
import request from './request'

export const fetchCases = (scene) => request.get('/evaluation/cases', { params: { scene } })
export const seedCases = () => request.post('/evaluation/cases/seed')
export const createCase = (payload) => request.post('/evaluation/cases', payload)
export const fetchRuns = (scene) => request.get('/evaluation/runs', { params: { scene } })
export const fetchResults = (run_id) => request.get(`/evaluation/runs/${run_id}/results`)
export const runEvaluation = (payload) => request.post('/evaluation/run', payload)
