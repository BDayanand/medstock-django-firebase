/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#15616d',
          dark: '#0f4952',
          light: '#1c7d8c',
        },
        brandAlt: '#ff9f1c',
        danger: '#c44536',
        success: '#2a9d8f',
        surface: {
          DEFAULT: '#ffffff',
          soft: '#eef4f5',
          bg: '#f4f7f8',
        },
        text: {
          DEFAULT: '#1f2f35',
          muted: '#5e7279',
        },
        line: '#d6e3e7',
      },
      fontFamily: {
        heading: ['Sora', 'sans-serif'],
        body: ['Manrope', 'sans-serif'],
      },
      boxShadow: {
        brand: '0 12px 26px rgba(21, 97, 109, 0.12)',
        card: '0 8px 18px rgba(11, 44, 49, 0.06)',
      },
      animation: {
        rise: 'rise 0.35s ease forwards',
        pulseCustom: 'pulse 0.9s ease infinite',
      },
      keyframes: {
        rise: {
          'from': { opacity: '0', transform: 'translateY(10px)' },
          'to': { opacity: '1', transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
}
