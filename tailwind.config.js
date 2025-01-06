/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './templates/**/*.html',
    './static/**/*.js',
    './static/**/*.html',
    './**/*.html',
  ],
  theme: {
    extend: {
      fontFamily: {
        // Ajoute Poppins comme police principale
        sans: ['Poppins', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
