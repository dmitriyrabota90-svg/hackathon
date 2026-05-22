import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172033",
        clinical: "#176B87",
        surface: "#F7F9FB",
        profpat: {
          primary: "#0d1117",
          secondary: "#161b22",
          card: "#1c2333",
          hover: "#242d3d",
          border: "#30363d",
          text: "#e6edf3",
          muted: "#8b949e",
          blue: "#58a6ff",
          green: "#3fb950",
          orange: "#d29922",
          red: "#f85149",
          purple: "#bc8cff",
        },
      },
    },
  },
  plugins: [],
};

export default config;
