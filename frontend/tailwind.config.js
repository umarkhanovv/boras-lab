/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}", "./public/**/*.html"],
  theme: {
    extend: {
      colors: {
        primary: { "50": "#f0f9ff", "500": "#0ea5e9", "600": "#0284c7", "700": "#0369a1" },
        brand: { DEFAULT: "#4F46E5", dark: "#3730A3" },
      },
      fontFamily: { sans: ["Inter", "system-ui", "sans-serif"] },
    },
  },
  plugins: [],
};
