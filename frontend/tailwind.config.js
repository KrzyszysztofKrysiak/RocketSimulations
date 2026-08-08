/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: '#0A0E1A',
          surface: '#111827',
          elevated: '#1C2333',
        },
        accent: {
          fire: '#F97316',
          sky: '#3B82F6',
          plasma: '#8B5CF6',
        },
        status: {
          success: '#22C55E',
          warning: '#EAB308',
          danger: '#EF4444',
        },
        text: {
          primary: '#F9FAFB',
          muted: '#6B7280',
        },
        border: '#1F2937',
      },
      fontFamily: {
        ui: ['Space Grotesk', 'DM Sans', 'sans-serif'],
        data: ['JetBrains Mono', 'monospace'],
        display: ['Orbitron', 'Exo 2', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
