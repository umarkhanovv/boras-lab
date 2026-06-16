// src/types/project.ts
export interface Project {
  id: number;
  title: string;
  description: string;
  owner: {
    id: number;
    name: string;
  };
  tech_stack: string[];
  required_skills: string[];
  team_size: number;
  duration_weeks: number;
  deadline: string; // ISO date
  status: "DRAFT" | "OPEN" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED";
  match_score?: number; // optional for student view
}
