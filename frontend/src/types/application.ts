// src/types/application.ts
export interface Application {
  id: number;
  project: {
    id: number;
    title: string;
  };
  status: "PENDING" | "ACCEPTED" | "REJECTED";
  cover_letter: string;
  created_at: string; // ISO date
}
