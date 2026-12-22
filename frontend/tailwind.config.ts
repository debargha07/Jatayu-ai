import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Strict 3-color brand system: Cream (65%), Ink (25%), Orchid Pink (10%)
        cream: {
          DEFAULT: "#F5EBDD",
          light: "#FDFBF7",
          subtle: "#ECE0D0",
          card: "#FFFFFF",
          surface: "#FAF4EA",
          border: "#E3D5C3",
        },
        ink: {
          DEFAULT: "#191516",
          light: "#2A2325",
          muted: "#5C5154",
          subtle: "#8A7D81",
          faint: "#B8ABB0",
          border: "#E2D5C3",
        },
        orchid: {
          DEFAULT: "#E9A0C9",
          hover: "#DF8CB9",
          light: "#FDF2F7",
          subtle: "#F7DBEA",
          muted: "#E9A0C933",
          border: "#E9A0C980",
          dark: "#A34878",
        },

        // Semantic bindings adhering strictly to Cream & Ink
        background: "#F5EBDD",
        surface: "#FFFFFF",
        secondary: "#FAF4EA",
        elevated: "#FFFFFF",
        border: "#E3D5C3",
        text: {
          primary: "#191516",
          secondary: "#5C5154",
          muted: "#8A7D81",
        },
        // Accent token mapped directly to Orchid Pink
        accent: {
          DEFAULT: "#E9A0C9",
          hover: "#DF8CB9",
          foreground: "#191516",
        },
        // Status colors tinted in warm editorial tones
        success: "#4A8561",
        warning: "#B8833B",
        error: "#B84A4A",
      },
      fontFamily: {
        sans: ["'Plus Jakarta Sans'", "'DM Sans'", "system-ui", "-apple-system", "sans-serif"],
        heading: ["'Plus Jakarta Sans'", "system-ui", "sans-serif"],
        serif: ["'Newsreader'", "Georgia", "serif"],
        mono: ["'JetBrains Mono'", "Courier New", "monospace"],
      },
      borderRadius: {
        pill: "9999px",
        feature: "28px",
        card: "20px",
        mockup: "20px",
        lg: "20px",
        md: "14px",
        sm: "10px",
      },
      boxShadow: {
        pill: "0 2px 8px -1px rgba(25, 21, 22, 0.08)",
        card: "0 4px 20px -2px rgba(25, 21, 22, 0.06), 0 1px 4px 0 rgba(25, 21, 22, 0.04)",
        elevated: "0 12px 36px -4px rgba(25, 21, 22, 0.12), 0 2px 8px -2px rgba(25, 21, 22, 0.06)",
        float: "0 20px 48px -8px rgba(25, 21, 22, 0.16)",
        orchid: "0 8px 24px -4px rgba(233, 160, 201, 0.45)",
        subtle: "0 2px 12px -2px rgba(25, 21, 22, 0.05)",
      },
      animation: {
        "marquee-slow": "marquee 32s linear infinite",
        "float-gentle": "float 6s ease-in-out infinite",
        "pulse-subtle": "pulseSubtle 3s ease-in-out infinite",
      },
      keyframes: {
        marquee: {
          "0%": { transform: "translateX(0%)" },
          "100%": { transform: "translateX(-50%)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-8px)" },
        },
        pulseSubtle: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.85" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
