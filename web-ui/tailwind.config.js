/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Agent status colors
        'agent-idle': '#6B7280',
        'agent-active': '#10B981',
        'agent-pending': '#F59E0B',
        'agent-error': '#EF4444',
        // Sub-agent colors (from implementation plan)
        'resource-scout': '#06B6D4',  // cyan
        'careersplus': '#10B981',      // green
        'networking': '#A855F7',       // purple
        'interview-coach': '#F97316',  // orange
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
    },
  },
  plugins: [],
}
