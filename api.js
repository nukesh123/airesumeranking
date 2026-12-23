import axios from 'axios';
sed -i 's|../services/api|./api.js|' uploadpage.jsx dashboardpage.jsxconst API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login', data),
};

// Resume API
export const resumeAPI = {
  parseResume: (formData) => api.post('/api/parse-resume', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  analyze: (data) => api.post('/api/analyze', data),
  recruiterSimulation: (data) => api.post('/api/recruiter-simulation', data),
  jobMatchProbability: (data) => api.post('/api/job-match-probability', data),
  generateInterviewQuestions: (data) => api.post('/api/generate-interview-questions', data),
  analyzeResumeDNA: (data) => api.post('/api/resume-dna', data),
  generateHeatmap: (data) => api.post('/api/resume-heatmap', data),
  suggestKeywords: (data) => api.post('/api/suggest-keywords', data),
  personalizeResume: (data, target) => api.post(`/api/personalize-resume?target=${target}`, data),
};

// User API
export const userAPI = {
  getHistory: (userId) => api.get(`/api/history/${userId}`),
  getProgress: (userId) => api.get(`/api/user-progress/${userId}`),
};

export default api;
