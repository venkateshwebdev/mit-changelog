import axios from "axios";

const API_BASE_URL =
  process.env.REACT_APP_API_URL || "http://localhost:5000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Add request interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error("API Error:", error);
    return Promise.reject(error);
  }
);

export const logAIService = {
  // Health check
  healthCheck: () => api.get("/health"),

  // Summarization APIs
  summarization: {
    analyze: (params = {}) => api.post("/summarization", params),
    getPatternDetails: (patternId, queryParams = {}) =>
      api.get(`/summarization/pattern/${encodeURIComponent(patternId)}`, {
        params: queryParams,
      }),
  },

  // Clustering APIs
  clustering: {
    analyze: (params = {}) => api.post("/clustering", params),
    getClusterDetails: (clusterId) =>
      api.get(`/clustering/cluster/${clusterId}`),
  },

  // Anomaly Detection APIs
  anomalyDetection: {
    analyze: (params = {}) => api.post("/anomaly-detection", params),
    filter: (filters = {}) => api.post("/anomaly-detection/filter", filters),
  },
};

export default api;
