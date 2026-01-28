import axios from 'axios';

// Get backend URL from environment variable
const API_BASE_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8001';

/**
 * Initialize chat for a specific case
 * This fetches and prepares the judgment (may take 10-30 seconds)
 * @param {string} caseId - The case ID to initialize chat for
 * @returns {Promise<Object>} - Initialization result
 */
export const initializeChat = async (caseId) => {
  try {
    const response = await axios.post(
      `${API_BASE_URL}/api/chat/initialize`,
      { case_id: caseId },
      {
        timeout: 60000, // 60 second timeout for long operation
        headers: {
          'Content-Type': 'application/json'
        }
      }
    );
    return response.data;
  } catch (error) {
    console.error('Error initializing chat:', error);
    if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail);
    }
    throw new Error(error.message || 'Failed to initialize chat');
  }
};

/**
 * Ask a question about a judgment
 * @param {string} caseId - The case ID
 * @param {string} question - The question to ask
 * @param {Array} chatHistory - Optional chat history
 * @returns {Promise<Object>} - Answer response
 */
export const askQuestion = async (caseId, question, chatHistory = null) => {
  try {
    const response = await axios.post(
      `${API_BASE_URL}/api/chat/ask`,
      {
        case_id: caseId,
        question: question,
        chat_history: chatHistory
      },
      {
        timeout: 30000, // 30 second timeout
        headers: {
          'Content-Type': 'application/json'
        }
      }
    );
    return response.data;
  } catch (error) {
    console.error('Error asking question:', error);
    if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail);
    }
    throw new Error(error.message || 'Failed to get answer');
  }
};

/**
 * Clear cached judgment data (optional)
 * @param {string} caseId - The case ID to clear cache for
 * @returns {Promise<Object>} - Clear cache result
 */
export const clearCache = async (caseId) => {
  try {
    const response = await axios.delete(
      `${API_BASE_URL}/api/chat/cache/${caseId}`,
      {
        headers: {
          'Content-Type': 'application/json'
        }
      }
    );
    return response.data;
  } catch (error) {
    console.error('Error clearing cache:', error);
    if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail);
    }
    throw new Error(error.message || 'Failed to clear cache');
  }
};

export default {
  initializeChat,
  askQuestion,
  clearCache
};
