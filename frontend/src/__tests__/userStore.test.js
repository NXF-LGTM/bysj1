/**
 * @vitest-environment jsdom
 * userStore 状态管理测试
 */
import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useUserStore } from '@/stores/userStore'

describe('useUserStore', () => {
  beforeEach(() => {
    // 每次测试前创建新的 Pinia 实例
    setActivePinia(createPinia())
    // 清理 localStorage
    localStorage.clear()
  })

  it('初始状态为空', () => {
    const store = useUserStore()
    expect(store.username).toBe('')
    expect(store.userId).toBeNull()
    expect(store.isAuthenticated).toBe(false)
    expect(store.userRole).toBe('')
    expect(store.userPermissions).toEqual([])
  })

  it('setUsername 设置用户名并同步 localStorage', () => {
    const store = useUserStore()
    store.setUsername('testuser')
    expect(store.username).toBe('testuser')
    expect(localStorage.getItem('username')).toBe('testuser')
  })

  it('setUserId 设置用户ID并标记认证状态', () => {
    const store = useUserStore()
    store.setUserId('12345')
    expect(store.userId).toBe('12345')
    expect(store.isAuthenticated).toBe(true)
    expect(localStorage.getItem('userId')).toBe('12345')
  })

  it('setUserRole 设置角色', () => {
    const store = useUserStore()
    store.setUserRole('admin')
    expect(store.userRole).toBe('admin')
    expect(localStorage.getItem('userRole')).toBe('admin')
  })

  it('setUserPermissions 设置权限列表', () => {
    const store = useUserStore()
    const perms = ['analysis', 'predict_result', 'model_evaluation']
    store.setUserPermissions(perms)
    expect(store.userPermissions).toEqual(perms)
    expect(JSON.parse(localStorage.getItem('userPermissions'))).toEqual(perms)
  })

  it('logout 清空所有状态和 localStorage', () => {
    const store = useUserStore()
    store.setUsername('testuser')
    store.setUserId('12345')
    store.setUserRole('admin')
    store.setUserPermissions(['analysis'])
    localStorage.setItem('sessionId', 'test-session')

    store.logout()

    expect(store.username).toBe('')
    expect(store.userId).toBeNull()
    expect(store.isAuthenticated).toBe(false)
    expect(store.userRole).toBe('')
    expect(store.userPermissions).toEqual([])
    // localStorage 应被清空
    expect(localStorage.getItem('userId')).toBeNull()
    expect(localStorage.getItem('username')).toBeNull()
    expect(localStorage.getItem('userRole')).toBeNull()
    expect(localStorage.getItem('userPermissions')).toBeNull()
    expect(localStorage.getItem('sessionId')).toBeNull()
  })

  it('从 localStorage 恢复会话', () => {
    // 模拟已有登录状态的 localStorage
    localStorage.setItem('sessionId', 'existing-session')
    localStorage.setItem('userId', '999')
    localStorage.setItem('username', 'existinguser')
    localStorage.setItem('userRole', 'user')

    // 创建新的 store（应自动从 localStorage 恢复）
    const store = useUserStore()
    expect(store.username).toBe('existinguser')
    expect(store.userId).toBe('999')
    expect(store.isAuthenticated).toBe(true)
    expect(store.userRole).toBe('user')
  })
})
