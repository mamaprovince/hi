// 岗位与采集接口
import request from './request'

export const fetchJobs = (params) => request.get('/jobs', { params })
export const fetchJobDetail = (id) => request.get(`/jobs/${id}`)
export const createJob = (payload) => request.post('/jobs', payload)
export const parseJob = (id) => request.post(`/jobs/${id}/parse`)
export const triggerCrawl = (payload) => request.post('/jobs/crawl', payload)
