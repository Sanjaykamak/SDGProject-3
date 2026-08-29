/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          50: "#F6F8F5",
        },
        brand: {
          700: "#166534",
          600: "#15803D",
          500: "#16A34A",
        },
      },
      fontFamily: {
        sans: ["IBM Plex Sans", "Segoe UI", "system-ui", "sans-serif"],
        display: ["IBM Plex Sans", "Segoe UI", "sans-serif"],
      },
      boxShadow: {
        panel: "0 1px 2px rgba(17, 24, 39, 0.05)",
        lift: "0 8px 24px rgba(22, 101, 52, 0.10)",
      },
    },
  },
  plugins: [],
};
