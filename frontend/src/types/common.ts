// src/types/common.ts
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface ApiResponse<T = unknown> {
  data: T;
  message: string;
  success: boolean;
}
