import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#070B1A",
          900: "#0B1023",
          850: "#0E142E",
          800: "#121A38",
          700: "#1A2448",
          600: "#253059",
        },
        teal: { glow: "#14B8A6", soft: "#2DD4BF" },
        grape: { 500: "#8B5CF6", 400: "#A78BFA", 300: "#C4B5FD" },
      },
      fontFamily: {
        sans: ["ui-sans-serif", "system-ui", "-apple-system", "Segoe UI", "Roboto", "Helvetica Neue", "Arial", "sans-serif"],
      },
      boxShadow: {
        panel: "0 8px 30px rgba(2, 6, 23, 0.45)",
        glow: "0 0 24px rgba(20, 184, 166, 0.25)",
      },
    },
  },
  plugins: [],
};
export default config;
