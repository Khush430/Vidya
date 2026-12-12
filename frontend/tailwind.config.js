/** Same theme the AI builder used, now bundled locally instead of loaded from a CDN. */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', 'Helvetica', 'Arial', 'sans-serif'],
        mono: ['"JetBrains Mono"', '"Fira Code"', 'Consolas', 'Monaco', '"Courier New"', 'monospace'],
      },
      colors: {
        agency: {
          950: 'var(--bg-950)', 900: 'var(--bg-900)', 850: 'var(--bg-850)', 800: 'var(--bg-800)',
          700: 'var(--bg-700)', 600: 'var(--bg-600)', paper: 'var(--bg-paper)',
        },
        ink: {
          primary: 'var(--text-primary)', secondary: 'var(--text-secondary)',
          muted: 'var(--text-muted)', subtle: 'var(--text-subtle)',
        },
      },
    },
  },
  plugins: [],
};
