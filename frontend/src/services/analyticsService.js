import axios from 'axios';
import api from './api';

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8001';

const analyticsService = {
  /**
   * Get dashboard summary statistics
   */
  getDashboardSummary: async () => {
    const response = await api.get(`${BACKEND_URL}/api/analytics/dashboard-summary`);
    return response.data;
  },

  /**
   * Get outcome distribution with optional filters
   */
  getOutcomeDistribution: async (filters = {}) => {
    const response = await api.post(`${BACKEND_URL}/api/analytics/outcome-distribution`, filters);
    return response.data;
  },

  /**
   * Get yearly trend data with optional filters
   */
  getYearlyTrend: async (filters = {}) => {
    const response = await api.post(`${BACKEND_URL}/api/analytics/yearly-trend`, filters);
    return response.data;
  },

  /**
   * Get category statistics with optional filters
   */
  getCategoryStatistics: async (filters = {}) => {
    const response = await api.post(`${BACKEND_URL}/api/analytics/category-statistics`, filters);
    return response.data;
  },

  /**
   * Get provision statistics
   * @param {string} type - 'article' or 'section'
   * @param {string|null} value - Optional specific provision value
   */
  getProvisionStatistics: async (type, value = null) => {
    const params = { type };
    if (value) {
      params.value = value;
    }
    const response = await api.get(`${BACKEND_URL}/api/analytics/provision-statistics`, { params });
    return response.data;
  },

  /**
   * Get bench statistics
   */
  getBenchStatistics: async () => {
    const response = await api.get(`${BACKEND_URL}/api/analytics/bench-statistics`);
    return response.data;
  },

  /**
   * Predict outcome based on case features
   */
  predictOutcome: async (caseFeatures) => {
    const response = await api.post(`${BACKEND_URL}/api/analytics/predict-outcome`, caseFeatures);
    return response.data;
  }
};

export default analyticsService;
