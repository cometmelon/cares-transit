import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'

export const api = axios.create({
    baseURL: API_BASE,
    headers: {
        'Content-Type': 'application/json',
    },
})

export const dashboardApi = {
    getStats: () => api.get('/dashboard/stats'),
    getSessions: () => api.get('/dashboard/sessions'),
}

export const usersApi = {
    getAll: () => api.get('/users'),
    getById: (id) => api.get(`/users/${id}`),
    getPersonalization: (id) => api.get(`/users/${id}/personalization`),
}

export const alertsApi = {
    getAll: () => api.get('/alerts'),
}

export const analyticsApi = {
    getPerformance: () => api.get('/analytics/performance'),
}

export const inferenceApi = {
    predict: (data) => api.post('/inference/predict', data),
}

export const healthApi = {
    calculateRisk: (data) => api.post('/health/risk', data),
}
