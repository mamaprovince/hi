// 简历接口
import request from './request'

export const generateResume = (job_id) => request.post('/resume/generate', { job_id })
export const fetchResumes = () => request.get('/resume')
export const buildDownloadUrl = (resume_id) => `/api/resume/${resume_id}/download`
