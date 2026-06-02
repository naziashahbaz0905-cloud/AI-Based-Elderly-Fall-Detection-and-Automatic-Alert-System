/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        surface: '#F3F8FA',
        card: '#FFFFFF',
        ink: '#132A34',
        primary: '#167F8A',
        accent: '#0CA678',
        alert: '#C92A2A',
        warning: '#E67700',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['"Manrope"', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 12px 30px rgba(12, 64, 82, 0.10)',
      },
      backgroundImage: {
        'dashboard-gradient': 'radial-gradient(circle at 20% 0%, rgba(22,127,138,0.12), transparent 35%), radial-gradient(circle at 100% 20%, rgba(12,166,120,0.14), transparent 30%)',
      },
    },
  },
  plugins: [],
}
