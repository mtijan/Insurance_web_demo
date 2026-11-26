import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { proxyOriginDiagnostics } from './dev/proxyOriginDiagnostics.ts'

const target = process.env.KEVIN_TEST_BACKEND_URL || 'http://127.0.0.1:8000'
const allowedHosts = process.env.VITE_ALLOWED_HOSTS
  ? process.env.VITE_ALLOWED_HOSTS.split(',').map(item => item.trim()).filter(Boolean)
  : undefined
const apiProxy = {
  '/api': {
    target,
    changeOrigin: true,
    configure: process.env.KEVIN_TEST_BACKEND_URL ? proxyOriginDiagnostics : undefined,
  },
}

// https://vite.dev/config/
export default defineConfig({
  server: { proxy: apiProxy, ...(allowedHosts ? { allowedHosts } : {}) },
  preview: { proxy: apiProxy, ...(allowedHosts ? { allowedHosts } : {}) },
  plugins: [
    react(),
    tailwindcss(),
  ],
})
