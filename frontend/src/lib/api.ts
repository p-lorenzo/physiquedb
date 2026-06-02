/**
 * PhysiqueDB — API Client Configuration
 *
 * Centralizes the base URL logic for all backend communication.
 * Uses the VITE_API_URL environment variable provided during build time
 * (e.g. by Cloudflare Pages) or falls back to localhost for development.
 */

// Vite automatically injects variables prefixed with VITE_ from .env files or environment
export const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

/**
 * Helper to construct full API URLs
 */
export const getApiUrl = (endpoint: string): string => {
  const cleanEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
  return `${API_BASE_URL}${cleanEndpoint}`;
};

// Example usage:
// fetch(getApiUrl("/quiz/init"))
