// src/components/ui/Modal.tsx
import React, { ReactNode } from "react";

interface Props {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: ReactNode;
}

const Modal: React.FC<Props> = ({ isOpen, onClose, title, children }) => {
  if (!isOpen) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-30">
      <div className="max-w-lg rounded bg-white p-6 shadow-lg">
        {title && <h2 className="mb-4 text-xl font-semibold">{title}</h2>}
        {children}
        <button
          onClick={onClose}
          className="mt-4 rounded bg-gray-200 px-3 py-1 hover:bg-gray-300"
        >
          Close
        </button>
      </div>
    </div>
  );
};

export default Modal;
