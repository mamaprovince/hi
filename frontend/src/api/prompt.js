// Prompt 模板与日志
import request from './request'

export const fetchPrompts = () => request.get('/prompts')
export const fetchDefaults = () => request.get('/prompts/defaults')
export const updatePrompt = (id, payload) => request.put(`/prompts/${id}`, payload)
export const createPrompt = (payload) => request.post('/prompts', payload)
export const activatePrompt = (id) => request.post(`/prompts/${id}/activate`)
export const fetchLogs = () => request.get('/prompts/logs')
