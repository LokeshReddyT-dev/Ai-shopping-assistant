/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        plum: {
          DEFAULT: "#4D3A4D",
          dark: "#3A2B3A",
          soft: "#664E66",
        },
        vibrant: {
          DEFAULT: "#BE5CA9",
          dark: "#A2468E",
          light: "#CF7BBE",
        },
        lavender: {
          DEFAULT: "#D59CC5",
          light: "#E4BED9",
          dark: "#BD7EAC",
        },
        blush: {
          DEFAULT: "#EADADA",
          light: "#F5ECEC",
          card: "#FCF8F8",
        },
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', "system-ui", "sans-serif"],
        display: ['"Playfair Display"', "Georgia", "serif"],
      },
      boxShadow: {
        sunset: "0 14px 40px -12px rgba(77, 58, 77, 0.22)",
        card: "0 8px 24px -8px rgba(77, 58, 77, 0.14)",
      },
    },
  },
  plugins: [],
};
