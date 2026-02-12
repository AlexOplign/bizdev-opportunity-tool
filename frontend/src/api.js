import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const api = {
  // Master data
  getMasterData: () => apiClient.get('/api/master-data'),
  
  // Search
  executeSearch: (searchParams) => apiClient.post('/api/search', searchParams),
  getAllResults: (skip = 0, limit = 100) => 
    apiClient.get('/api/results', { params: { skip, limit } }),
  updateResultStatus: (resultId, status, notes = null) =>
    apiClient.patch(`/api/results/${resultId}/status`, null, { 
      params: { status, notes } 
    }),
  
  // Saved searches
  createSavedSearch: (searchData) => apiClient.post('/api/saved-searches', searchData),
  getSavedSearches: () => apiClient.get('/api/saved-searches'),
  getSavedSearch: (id) => apiClient.get(`/api/saved-searches/${id}`),
  updateSavedSearch: (id, updateData) => 
    apiClient.put(`/api/saved-searches/${id}`, updateData),
  deleteSavedSearch: (id) => apiClient.delete(`/api/saved-searches/${id}`),
  executeSavedSearch: (id) => apiClient.post(`/api/saved-searches/${id}/execute`),
}

export default apiClient
