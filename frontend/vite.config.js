import { fileURLToPath, URL } from 'node:url'
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd())
  
  return {
    plugins: [
      vue(),
      vueDevTools(),
    ],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      },
    },
    server: {
      host: '0.0.0.0',
      port: 12341,
      open: false,        // ← 改成 false，禁止自动打开浏览器
      https: false,
      proxy: {
        '/api': {
          target: "http://127.0.0.1:12340",
          changeOrigin: true,
          secure: false,
          ws: true,
          headers: {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET,PUT,POST,DELETE,OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-Session-ID',
          },
          configure: (proxy, options) => {
            proxy.on('error', (err, req, res) => {
              console.log('proxy error', err);
            });
            proxy.on('proxyReq', (proxyReq, req, res) => {
              console.log('发送请求到:', req.url);
              if (req.headers['x-session-id']) {
                proxyReq.setHeader('X-Session-ID', req.headers['x-session-id']);
              }
            });
            proxy.on('proxyRes', (proxyRes, req, res) => {
              console.log('收到响应:', proxyRes.statusCode, req.url);
              proxyRes.headers['Access-Control-Allow-Origin'] = '*';
              proxyRes.headers['Access-Control-Allow-Methods'] = 'GET,PUT,POST,DELETE,OPTIONS';
              proxyRes.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Session-ID';
            });
          }
        },
        '/static': {
          target: "http://127.0.0.1:12340",
          changeOrigin: true,
          secure: false,
        },
      },
      cors: true,
      watch: {
        ignored: ['**/node_modules/**', '**/dist/**'],
      },
    }
  }
})