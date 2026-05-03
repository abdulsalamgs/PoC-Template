/** @type {import('tailwindcss').Config} */
import plugin from 'tailwindcss/plugin';

export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#05080f',
          900: '#0a0f1a',
          800: '#0f172a',
          700: '#172033',
          600: '#1e293b',
        },
        gold: {
          500: '#d4a017',
          400: '#e2b542',
          300: '#f0c869',
        },
        accent: {
          500: '#3b82f6',
          400: '#60a5fa',
          300: '#93c5fd',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'Helvetica Neue', 'Arial', 'sans-serif'],
        mono: ['JetBrains Mono', 'Menlo', 'Monaco', 'Consolas', 'Liberation Mono', 'Courier New', 'monospace'],
      },
      boxShadow: {
        evidence: '0 0 0 1px rgba(96,165,250,0.20), 0 8px 24px -8px rgba(8,12,30,0.65)',
      },
    },
  },
  plugins: [
    plugin(function({ addVariant }) {
      addVariant('theme-light', '.theme-light &');
    }),
  ],
};
