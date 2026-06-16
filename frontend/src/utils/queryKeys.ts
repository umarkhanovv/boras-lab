// src/utils/queryKeys.ts
export const queryKeys = {
  projects: {
    list: (params: Record<string, any>) => ["projects", "list", params] as const,
    detail: (id: number | string) => ["projects", "detail", id] as const,
  },
};
