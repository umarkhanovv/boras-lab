// src/components/projects/ProjectCard.tsx
import React from "react";
import type { Project } from "../../types/project";
import { Link } from "react-router-dom";

interface Props {
  project: Project;
}

const ProjectCard: React.FC<Props> = ({ project }) => {
  return (
    <div className="rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
      <Link to={`/projects/${project.id}`}>
        <h3 className="text-lg font-medium text-primary-600">{project.title}</h3>
      </Link>
      <p className="mt-1 text-sm text-gray-600 line-clamp-2">{project.description}</p>
      <div className="mt-2 flex flex-wrap gap-1 text-xs">
        {project.tech_stack.map((t) => (
          <span key={t} className="rounded bg-primary-100 px-2 py-0.5 text-primary-800">
            {t}
          </span>
        ))}
      </div>
      {project.match_score !== undefined && (
        <span className="mt-2 inline-block rounded bg-indigo-100 px-2 py-0.5 text-xs font-medium text-indigo-800">
          Match: {project.match_score}%
        </span>
      )}
    </div>
  );
};

export default ProjectCard;
