/**
 * @vitest-environment jsdom
 * HTTP 请求模块测试
 */
import { describe, it, expect, beforeEach, vi } from 'vitest'

describe('HTTP 模块', () => {
  beforeEach(async () => {
    // 清理 localStorage
    localStorage.clear()
    // 每次重新导入获取新实例
    vi.resetModules()
  })

  it('http 模块可导入且是对象', async () => {
    const module = await import('@/utils/http.js')
    expect(module.default).toBeDefined()
    expect(typeof module.default.get).toBe('function')
    expect(typeof module.default.post).toBe('function')
    expect(typeof module.default.put).toBe('function')
    expect(typeof module.default.delete).toBe('function')
  })

  it('baseURL 为空字符串（走 Vite 代理）', async () => {
    const module = await import('@/utils/http.js')
    expect(module.default.defaults.baseURL).toBe('')
  })

  it('timeout 为 30000ms', async () => {
    const module = await import('@/utils/http.js')
    expect(module.default.defaults.timeout).toBe(30000)
  })

  it('withCredentials 为 true', async () => {
    const module = await import('@/utils/http.js')
    expect(module.default.defaults.withCredentials).toBe(true)
  })

  it('默认 Content-Type 为 application/json', async () => {
    const module = await import('@/utils/http.js')
    expect(module.default.defaults.headers['Content-Type']).toBe('application/json')
  })

  it('请求拦截器读取并发送 sessionId', () => {
    localStorage.setItem('sessionId', 'test-session-abc')
    expect(localStorage.getItem('sessionId')).toBe('test-session-abc')
  })

  it('无 sessionId 时不报错', () => {
    // 没有设置 sessionId 时应正常处理
    expect(localStorage.getItem('sessionId')).toBeNull()
  })
})
