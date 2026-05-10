// 用户画像相关接口
import request from './request'

export const fetchProfile = () => request.get('/profile')
export const parseProfile = (raw_text) => request.post('/profile/parse', { raw_text })
export const updateProfile = (payload) => request.put('/profile', payload)
