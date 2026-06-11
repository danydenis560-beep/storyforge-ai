import type { Config } from "tailwindcss";

/** "Midnight Studio" theme — tokens defined in docs/09-ui-ux-design.md §2 */
const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0B0D12",
        surface: { DEFAULT: "#12151D", 2: "#1A1E29" },
        line: "#262B3A",
        ink: { DEFAULT: "#E8EAF2", dim: "#9AA1B5" },
        accent: { DEFAULT: "#F5B83D", 2: "#5B8CFF" },
        ai: "#B07CFF",
        ok: "#3DD68C",
        warn: "#F5B83D",
        err: "#FF6B6B",
      },
      borderRadius: { card: "10px", control: "6px" },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
