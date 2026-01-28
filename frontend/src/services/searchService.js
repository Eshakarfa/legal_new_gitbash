import api from './api'

/**
 * Perform keyword-based BM25 search
 * @param {string} query - Search query
 * @param {object} filters - Optional filters
 * @param {number} page - Page number (1-indexed)
 * @param {number} pageSize - Results per page
 * @returns {Promise<object>} Search results
 */
export const keywordSearch = async (query, filters = {}, page = 1, pageSize = 20) => {
  try {
    const response = await api.post('/search/keyword', {
      query,
      filters,
      page,
      page_size: pageSize
    })
    return response.data
  } catch (error) {
    console.error('Keyword search error:', error)
    throw error
  }
}

/**
 * Perform semantic search using Legal-BERT embeddings
 * @param {string} description - Natural language case description
 * @param {object} filters - Optional filters
 * @param {number} topK - Number of results to return
 * @returns {Promise<object>} Search results
 */
export const semanticSearch = async (description, filters = {}, topK = 20) => {
  try {
    const response = await api.post('/search/semantic', {
      description,
      filters,
      top_k: topK
    })
    return response.data
  } catch (error) {
    console.error('Semantic search error:', error)
    throw error
  }
}

/**
 * Perform hybrid search combining keyword and semantic approaches
 * @param {string} query - Search query
 * @param {object} filters - Optional filters
 * @param {number} topK - Number of results to return
 * @returns {Promise<object>} Search results
 */
export const hybridSearch = async (query, filters = {}, topK = 20) => {
  try {
    const response = await api.post('/search/hybrid', {
      query,
      filters,
      top_k: topK
    })
    return response.data
  } catch (error) {
    console.error('Hybrid search error:', error)
    throw error
  }
}
