// src/types/auth.ts
export type UserRole = "STUDENT" | "OWNER";

export interface User {
  id: number;
  email: string;
  role: UserRole;
}
