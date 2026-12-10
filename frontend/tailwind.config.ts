import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        emami: {
          ink: "#18332d",
          green: "#1d6b50",
          gold: "#d8a645",
          canvas: "#f4f6f3",
        },
      },
    },
  },
  plugins: [],
};

export default config;
