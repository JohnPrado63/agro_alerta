/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Manrope', 'ui-sans-serif', 'system-ui', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'sans-serif'],
      },
      fontSize: {
        page: ['1.5rem', { lineHeight: '2rem', letterSpacing: '-0.025em' }],
        metric: ['1.875rem', { lineHeight: '2.25rem', letterSpacing: '-0.025em' }],
      },
      spacing: {
        sidebar: '16rem',
        'sidebar-collapsed': '5rem',
        header: '4.5rem',
      },
      borderRadius: {
        control: '0.5rem',
        panel: '0.75rem',
        badge: '9999px',
      },
      boxShadow: {
        panel: '0 2px 6px -1px rgb(17 24 39 / 0.08), 0 1px 3px -1px rgb(17 24 39 / 0.06)',
        elevated: '0 12px 32px -12px rgb(17 24 39 / 0.2)',
      },
      colors: {
        primary: '#14532D',
        'primary-hover': '#166534',
        'primary-soft': '#DCFCE7',
        accent: '#B7791F',
        app: '#F7F7F5',
        surface: '#FFFFFF',
        border: '#E5E7EB',
        content: '#111827',
        secondary: '#4B5563',
        muted: '#6B7280',
        subtle: '#9CA3AF',
        success: '#16A34A',
        'success-soft': '#DCFCE7',
        watch: '#CA8A04',
        'watch-soft': '#FEF9C3',
        alert: '#EA580C',
        'alert-soft': '#FFEDD5',
        danger: '#DC2626',
        'danger-soft': '#FEE2E2',
        temperature: '#EA580C',
        precipitation: '#2563EB',
        humidity: '#0D9488',
        wind: '#7C3AED',
        frost: '#0EA5E9',
        'chart-grid': '#E5E7EB',
      },
    },
  },
  plugins: [],
}
