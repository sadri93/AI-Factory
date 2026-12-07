import type { Connect, Plugin, ProxyOptions } from 'vite'

const prefix = '/hermes'
const runs = '/hermes/v1/runs'
const runDetails = /^\/hermes\/v1\/runs\/run_[a-f0-9]{32}(?:\/events)?$/
const runStop = /^\/hermes\/v1\/runs\/run_[a-f0-9]{32}\/stop$/

export function hermesProxy(key: string, port: string): Plugin {
  const guard: Connect.NextHandleFunction = (request, response, next) => {
    const path = request.url ?? ''
    if (!path.startsWith(`${prefix}/`)) return next()

    const localBrowser =
      request.socket.remoteAddress === '127.0.0.1' &&
      /^127\.0\.0\.1:\d+$/.test(request.headers.host ?? '') &&
      request.headers['sec-fetch-site'] === 'same-origin'
    const allowed =
      (request.method === 'GET' && runDetails.test(path)) ||
      (request.method === 'POST' && (path === runs || runStop.test(path)))
    if (localBrowser && allowed) return next()

    response.writeHead(localBrowser ? 404 : 403).end()
  }
  const options = {
    host: '127.0.0.1',
    cors: false,
    proxy: {
      [`${prefix}/`]: {
        target: `http://127.0.0.1:${port}`,
        changeOrigin: true,
        rewrite: (path) => path.slice(prefix.length),
        configure: (proxy) => {
          proxy.on('proxyReq', (forwarded) => {
            forwarded.setHeader('Authorization', `Bearer ${key}`)
            forwarded.removeHeader('origin')
            forwarded.removeHeader('cookie')
          })
        },
      } satisfies ProxyOptions,
    },
  }
  return {
    name: 'local-hermes-proxy',
    config: () => ({ server: options, preview: options }),
    configureServer: ({ middlewares }) => {
      middlewares.use(guard)
    },
    configurePreviewServer: ({ middlewares }) => {
      middlewares.use(guard)
    },
  }
}
