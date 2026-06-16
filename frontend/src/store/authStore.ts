// src/store/authStore.ts
import { create } from "zustand";
import { devtools } from "zustand/middleware";
import api from "../api/axios";
import type { User } from "../types/auth";

interface AuthState {
  user: User | null;
  accessToken: string | null;
  isLoading: boolean;
  setAuth: (user: User, token: string) => void;
  logout: () => Promise<void>;
  initAuth: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  devtools((set, get) => ({
    user: null,
    accessToken: null,
    isLoading: false,
    setAuth(user, token) {
      set({ user, accessToken: token, isLoading: false });
    },
    async logout() {
      try {
        await api.post("/auth/logout", {});
      } catch {}
      set({ user: null, accessToken: null, isLoading: false });
      window.location.href = "/login";
    },
    async initAuth() {
      set({ isLoading: true });
      try {
        const meRes = await api.get("/auth/me");
        const user = meRes.data?.data as User;
        const token = get().accessToken;
        if (user && token) {
          set({ user, isLoading: false });
          return;
        }
      } catch {}
      // try refresh
      try {
        const refreshRes = await api.post("/auth/refresh", {}, { withCredentials: true });
        const newToken = refreshRes.data?.accessToken as string;
        if (newToken) {
          const meRes = await api.get("/auth/me");
          const user = meRes.data?.data as User;
          set({ accessToken: newToken, user, isLoading: false });
          return;
        }
      } catch {}
      set({ user: null, accessToken: null, isLoading: false });
      window.location.href = "/login";
    },
  }))
);
