/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        gold: {
          100: "#f6e7c1",
          200: "#ecd39a",
          300: "#e0bd6d",
          400: "#d4a94a",
          500: "#c9962f",
          600: "#a87a22",
        },
        ink: {
          900: "#0a0a0c",
          800: "#121216",
          700: "#1a1a20",
          600: "#24242c",
        },
      },
      fontFamily: {
        serif: ['"Playfair Display"', "Georgia", "serif"],
        sans: ['"Inter"', "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};