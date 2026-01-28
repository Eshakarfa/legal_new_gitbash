import api from './api'

/**
 * Get detailed information about a specific case
 * @param {string} caseId - Case identifier
 * @returns {Promise<object>} Case details
 */
export const getCaseById = async (caseId) => {
  try {
    const response = await api.get(`/cases/${caseId}`)
    return response.data
  } catch (error) {
    console.error('Get case by ID error:', error)
    throw error
  }
}

/**
 * Get related cases for a specific case
 * @param {string} caseId - Case identifier
 * @param {number} topK - Number of related cases to return (default 10)
 * @returns {Promise<object>} Related cases with similarity scores
 */
export const getRelatedCases = async (caseId, topK = 10) => {
  try {
    const response = await api.get(`/cases/${caseId}/related`, {
      params: { top_k: topK }
    })
    return response.data
  } catch (error) {
    console.error('Get related cases error:', error)
    throw error
  }
}

/**
 * Get all cases mentioning a specific Article or Section
 * @param {string} type - Either "article" or "section"
 * @param {string} value - Provision value (e.g., "Article 21", "Section 302 IPC")
 * @param {number} page - Page number (default 1)
 * @param {number} pageSize - Results per page (default 20)
 * @returns {Promise<object>} Paginated cases
 */
export const getCasesByProvision = async (type, value, page = 1, pageSize = 20) => {
  try {
    const response = await api.get('/cases/by-provision', {
      params: {
        type,
        value,
        page,
        page_size: pageSize
      }
    })
    return response.data
  } catch (error) {
    console.error('Get cases by provision error:', error)
    throw error
  }
}

/**
 * Get all unique articles with case counts
 * @returns {Promise<object>} List of articles with counts
 */
export const getAllArticles = async () => {
  try {
    const response = await api.get('/provisions/articles')
    return response.data
  } catch (error) {
    console.error('Get all articles error:', error)
    throw error
  }
}

/**
 * Get all unique sections with case counts
 * @returns {Promise<object>} List of sections with counts
 */
export const getAllSections = async () => {
  try {
    const response = await api.get('/provisions/sections')
    return response.data
  } catch (error) {
    console.error('Get all sections error:', error)
    throw error
  }
}

/**
 * Get statistics for a specific case
 * @param {string} caseId - Case identifier
 * @returns {Promise<object>} Case statistics
 */
export const getCaseStatistics = async (caseId) => {
  try {
    const response = await api.get(`/cases/${caseId}/statistics`)
    return response.data
  } catch (error) {
    console.error('Get case statistics error:', error)
    throw error
  }
}
