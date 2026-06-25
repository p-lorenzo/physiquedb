import axios from "axios";

/**
 * PhysiqueDB — API Client Configuration
 *
 * Centralizes the base URL logic for all backend communication.
 * Uses the VITE_API_URL environment variable provided during build time
 * (e.g. by Cloudflare Pages) or falls back to localhost for development.
 */

// Vite automatically injects variables prefixed with VITE_ from .env files or environment
export const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000";

/**
 * Pre-configured axios instance for all API calls
 */
const api = axios.create({
  baseURL: API_BASE_URL,
});

// Add request interceptor to dynamically inject authorization header if token exists
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export default api;

export const requestPasswordReset = async (email: string) => {
  const response = await api.post("/api/auth/forgot-password", { email });
  return response.data;
};

export const resetPassword = async (token: string, password: string) => {
  const response = await api.post("/api/auth/reset-password", { token, password });
  return response.data;
};

/**
 * Helper to construct full API URLs (legacy/fallback)
 */
export const getApiUrl = (endpoint: string): string => {
  const cleanEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
  return `${API_BASE_URL}${cleanEndpoint}`;
};
