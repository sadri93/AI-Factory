/// <reference types="vitest/config" />
import { fileURLToPath, URL } from 'node:url'

import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

import { hermesProxy } from './hermes-proxy.ts'

export default defineConfig(({ command, mode }) => {
  const enabled = loadEnv(mode, process.cwd()).VITE_ENABLE_HERMES === 'true'
  const key = process.env.HERMES_API_KEY
  const port = process.env.HERMES_API_PORT ?? '8642'
  if (
    enabled &&
    command === 'serve' &&
    (!key || !/^\d{1,5}$/.test(port) || Number(port) < 1 || Number(port) > 65535)
  ) {
    throw new Error('Hermes requires HERMES_API_KEY and a valid HERMES_API_PORT.')
  }
  return {
    plugins: [react(), tailwindcss(), enabled && key ? hermesProxy(key, port) : false],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url)),
      },
    },
    build: {
      rolldownOptions: {
        output: {
          // Stable vendor groups are cached by browsers across application releases.
          codeSplitting: {
            groups: [
              {
                name: 'react',
                test: /node_modules[\\/](react|react-dom|scheduler)[\\/]/,
                priority: 3,
              },
              { name: 'router', test: /node_modules[\\/]react-router[\\/]/, priority: 2 },
              { name: 'data', test: /node_modules[\\/](zod|@tanstack)[\\/]/, priority: 1 },
            ],
          },
        },
      },
    },
    test: {
      globals: true,
      environment: 'jsdom',
      setupFiles: ['./tests/setup.ts'],
      include: ['tests/**/*.test.{ts,tsx}'],
      css: false,
    },
  }
})
