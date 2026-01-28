import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 3000,
    strictPort: true,
    allowedHosts: [
      'lawbot-india-2.preview.emergentagent.com',
      'legalnexus-3.preview.emergentagent.com',
      '.preview.emergentagent.com',
      'localhost',
      '127.0.0.1'
    ],
    hmr: {
      clientPort: 3000
    }
  }
})