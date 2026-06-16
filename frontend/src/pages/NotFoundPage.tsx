// src/pages/NotFoundPage.tsx
import React from "react";
import { Link } from "react-router-dom";

const NotFoundPage: React.FC = () => (
  <div className="flex h-screen flex-col items-center justify-center p-8">
    <h1 className="text-3xl font-bold">404 – Not Found</h1>
    <Link to="/dashboard" className="mt-4 text-primary-600 underline">
      Go to Dashboard
    </Link>
  </div>
);

export default NotFoundPage;
