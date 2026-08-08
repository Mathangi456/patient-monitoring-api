import axios from "axios";
 
// Uses the deployed backend URL in production (set via Vercel env var),
// falls back to localhost for local development.
const baseURL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8001";
 
const api = axios.create({
  baseURL,
});
 
// Attach the JWT token to every request, if we have one saved
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
 
export default api;

