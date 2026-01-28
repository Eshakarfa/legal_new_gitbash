import api from './api'

/**
 * Legal Research Service
 * Handles API calls for the AI Legal Research Assistant
 */

/**
 * Conduct 4-phase legal research
 * @param {Object} params - Research parameters
 * @param {string} params.query - Research query (required)
 * @param {string} params.caseContext - Optional case context
 * @param {File[]} params.files - Optional array of files (PDFs/images)
 * @returns {Promise<Object>} Research result with report, sources, and session_id
 */
export const conductResearch = async ({ query, caseContext, files }) => {
    const formData = new FormData()

    formData.append('query', query)

    if (caseContext) {
        formData.append('case_context', caseContext)
    }

    if (files && files.length > 0) {
        files.forEach((file) => {
            formData.append('files', file)
        })
    }

    const response = await api.post('/legal-research/conduct', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
        timeout: 120000, // 2 minute timeout for research
    })

    return response.data
}

/**
 * Send a follow-up question about completed research
 * @param {Object} params - Chat parameters
 * @param {string} params.sessionId - Session ID from conductResearch
 * @param {string} params.question - Follow-up question
 * @param {Array} params.chatHistory - Previous chat messages
 * @returns {Promise<Object>} Chat response with answer and updated history
 */
export const sendFollowUpQuestion = async ({ sessionId, question, chatHistory }) => {
    const response = await api.post('/legal-research/chat', {
        session_id: sessionId,
        question: question,
        chat_history: chatHistory || []
    }, {
        timeout: 60000, // 1 minute timeout for chat
    })

    return response.data
}

/**
 * Get session information
 * @param {string} sessionId - Session ID
 * @returns {Promise<Object>} Session metadata
 */
export const getSessionInfo = async (sessionId) => {
    const response = await api.get(`/legal-research/session/${sessionId}`)
    return response.data
}

/**
 * Delete a research session
 * @param {string} sessionId - Session ID to delete
 * @returns {Promise<Object>} Deletion confirmation
 */
export const deleteSession = async (sessionId) => {
    const response = await api.delete(`/legal-research/session/${sessionId}`)
    return response.data
}

export default {
    conductResearch,
    sendFollowUpQuestion,
    getSessionInfo,
    deleteSession
}
