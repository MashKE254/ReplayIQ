// frontend/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path' // Import the 'path' module

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  
  // --- THIS IS THE FIX ---
  resolve: {
    alias: {
      // This tells Vite: "When you see an import for 'anychart/modules/stock',
      // the file you're *actually* looking for is this one:"
      'anychart/modules/stock': path.resolve(
        __dirname,
        'node_modules/anychart/dist/js/anychart-stock.min.js' 
      )
    }
  }
  // --- END OF FIX ---
})