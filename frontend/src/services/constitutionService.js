import axios from 'axios'

const API_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8001'

/**
 * Get all Parts of the Constitution
 */
export const getAllParts = async () => {
  try {
    const response = await axios.get(`${API_URL}/api/constitution/parts`)
    return response.data
  } catch (error) {
    console.error('Error fetching Parts:', error)
    throw error
  }
}

/**
 * Get all Articles in a specific Part
 */
export const getArticlesByPart = async (partNumber) => {
  try {
    const encodedPartNumber = encodeURIComponent(partNumber)
    const response = await axios.get(`${API_URL}/api/constitution/parts/${encodedPartNumber}/articles`)
    return response.data
  } catch (error) {
    console.error('Error fetching articles by part:', error)
    throw error
  }
}

/**
 * Get details of a specific Article
 */
export const getArticleByNumber = async (articleNumber) => {
  try {
    const encodedArticleNumber = encodeURIComponent(articleNumber)
    const response = await axios.get(`${API_URL}/api/constitution/articles/${encodedArticleNumber}`)
    return response.data
  } catch (error) {
    console.error('Error fetching article:', error)
    throw error
  }
}

/**
 * Get the Preamble
 */
export const getPreamble = async () => {
  try {
    const response = await axios.get(`${API_URL}/api/constitution/preamble`)
    return response.data
  } catch (error) {
    console.error('Error fetching Preamble:', error)
    throw error
  }
}

/**
 * Get all Schedules
 */
export const getSchedules = async () => {
  try {
    const response = await axios.get(`${API_URL}/api/constitution/schedules`)
    return response.data
  } catch (error) {
    console.error('Error fetching Schedules:', error)
    throw error
  }
}

/**
 * Search within Constitution text
 */
export const searchConstitution = async (query, partFilter = null) => {
  try {
    const response = await axios.post(`${API_URL}/api/constitution/search`, {
      query,
      part_filter: partFilter
    })
    return response.data
  } catch (error) {
    console.error('Error searching Constitution:', error)
    throw error
  }
}

/**
 * Get Constitution statistics
 */
export const getConstitutionStats = async () => {
  try {
    const response = await axios.get(`${API_URL}/api/constitution/stats`)
    return response.data
  } catch (error) {
    console.error('Error fetching Constitution stats:', error)
    throw error
  }
}
