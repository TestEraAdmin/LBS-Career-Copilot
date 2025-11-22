import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  server: {
    port: 5175,
    host: '127.0.0.1',
    proxy: {
      '/files': {
        target: 'http://127.0.0.1:9403',
        changeOrigin: true,
      },
    },
  },
})
