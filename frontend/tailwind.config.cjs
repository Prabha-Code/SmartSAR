module.exports = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["Space Grotesk", "IBM Plex Sans", "Segoe UI", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"]
      },
      colors: {
        ember: {
          500: "#ff6a3d",
          700: "#b8391b"
        },
        haze: {
          500: "#4fc3f7"
        }
      }
    }
  },
  plugins: []
};
