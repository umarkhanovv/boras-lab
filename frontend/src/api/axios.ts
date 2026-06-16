// src/api/axios.ts
import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from "axios";
import { useAuthStore } from "../store/authStore";

const apiBaseUrl = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

const api: AxiosInstance = axios.create({
  baseURL: apiBaseUrl,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor – attach auth header if token present
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().accessToken;
  if (token) {
    config.headers = config.headers ?? {};
    (config.headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }
  return config;
});

// Helper to perform token refresh
async function refreshToken(): Promise<boolean> {
  try {
    const response = await axios.post(
      `${apiBaseUrl}/auth/refresh`,
      {},
      { withCredentials: true }
    );
    const newAccess = response.data?.accessToken;
    if (newAccess) {
      // set dummy user; actual user will be fetched via initAuth later
      useAuthStore.getState().setAuth({} as any, newAccess);
      return true;
    }
    return false;
  } catch (e) {
    return false;
  }
}

// Response interceptor – handle 401 refresh flow
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    if (error.response?.status !== 401) {
      return Promise.reject(error);
    }
    const originalConfig = error.config as InternalAxiosRequestConfig & { _retry?: boolean };
    if (originalConfig._retry) {
      await useAuthStore.getState().logout();
      window.location.href = "/login";
      return Promise.reject(error);
    }
    originalConfig._retry = true;
    const refreshed = await refreshToken();
    if (refreshed) {
      const newToken = useAuthStore.getState().accessToken;
      if (newToken) {
        originalConfig.headers = originalConfig.headers ?? {};
        (originalConfig.headers as Record<string, string>)["Authorization"] = `Bearer ${newToken}`;
      }
      return api(originalConfig);
    }
    await useAuthStore.getState().logout();
    window.location.href = "/login";
    return Promise.reject(error);
  }
);

export default api;
