`<template>
  <div class="users-view">
    <div class="section-header">
      <h3>用户管理</h3>
      <div class="header-actions">
        <div class="search-box">
          <input type="text" v-model="searchKeyword" placeholder="搜索用户名或邮箱..." @input="handleSearch" />
        </div>
        <button v-if="canManageUsers" class="add-btn" @click="showAddUser = true">
          <span>+</span> 添加用户
        </button>
      </div>
    </div>

    <!-- 用户统计 -->
    <div class="user-stats">
      <div class="stat-item">
        <span class="stat-label">总用户数</span>
        <span class="stat-value">{{ filteredUsers.length }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">管理员</span>
        <span class="stat-value">{{ adminUsersCount }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">编辑者</span>
        <span class="stat-value">{{ editorUsersCount }}</span>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>

    <!-- 用户列表 -->
    <div v-else class="table-container">
      <table class="users-table">
        <thead>
          <tr>
            <th>用户ID</th>
            <th>用户名</th>
            <th>邮箱</th>
            <th>角色</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in paginatedUsers" :key="user.id">
            <td>{{ user.id }}</td>
            <td>
              <div class="user-info">
                <div class="user-avatar">{{ user.username.charAt(0).toUpperCase() }}</div>
                <span>{{ user.username }}</span>
              </div>
            </td>
            <td>{{ user.email || '未设置' }}</td>
            <td>
              <span class="role-tag" :class="user.role">{{ getRoleLabel(user.role) }}</span>
            </td>
            <td>{{ formatDate(user.create_time) }}</td>
            <td>
              <div class="action-buttons">
                <button v-if="canManageUsers" class="edit-btn" @click="editUser(user)">编辑</button>
                <button v-if="canManageUsers" class="delete-btn" @click="deleteUser(user)"
                  :disabled="user.id === currentUserId">删除</button>
                <span v-if="!canManageUsers" class="no-permission">无权限操作</span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="!loading">
      <button class="page-btn" :disabled="currentPage === 1" @click="currentPage--">
        上一页
      </button>
      <span class="page-info">
        第 {{ currentPage }} 页，共 {{ totalPages }} 页
      </span>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="currentPage++">
        下一页
      </button>
    </div>

    <!-- 添加用户模态框 -->
    <div v-if="showAddUser" class="modal-overlay" @click="showAddUser = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h4>添加新用户</h4>
          <button class="close-btn" @click="showAddUser = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="newUser.username" placeholder="请输入用户名" />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input type="email" v-model="newUser.email" placeholder="请输入邮箱" />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="newUser.role">
              <option v-for="role in roles" :key="role.role" :value="role.role">
                {{ role.display_name }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>初始密码</label>
            <input type="password" v-model="newUser.password" placeholder="请输入初始密码" />
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showAddUser = false">取消</button>
          <button class="confirm-btn" @click="addUser" :disabled="isSubmitting">
            {{ isSubmitting ? '添加中...' : '确认添加' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 编辑用户模态框 -->
    <div v-if="showEditUser" class="modal-overlay" @click="showEditUser = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h4>编辑用户</h4>
          <button class="close-btn" @click="showEditUser = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="editingUser.username" placeholder="请输入用户名" />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input type="email" v-model="editingUser.email" placeholder="请输入邮箱" />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="editingUser.role">
              <option v-for="role in roles" :key="role.role" :value="role.role">
                {{ role.display_name }}
              </option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showEditUser = false">取消</button>
          <button class="confirm-btn" @click="updateUser" :disabled="isSubmitting">
            {{ isSubmitting ? '更新中...' : '确认更新' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/userStore'
import http from '@/utils/http'

const userStore = useUserStore()

// 响应式数据
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const showAddUser = ref(false)
const showEditUser = ref(false)
const loading = ref(false)
const isSubmitting = ref(false)

const users = ref([])
const currentUserId = computed(() => userStore.userId)

// 权限控制
const isAdmin = computed(() => userStore.userRole === 'admin')
const canManageUsers = computed(() => ['admin'].includes(userStore.userRole));

const roles = [
  { role: 'admin', display_name: '管理员' },
  { role: 'user', display_name: '用户' }
];

const newUser = ref({
  username: '',
  email: '',
  role: 'editor',
  password: ''
});

const editingUser = ref({
  id: null,
  username: '',
  email: '',
  role: 'editor'
});

// 计算属性
const filteredUsers = computed(() => {
  if (!searchKeyword.value) return users.value
  return users.value.filter(user =>
    user.username.includes(searchKeyword.value) ||
    (user.email && user.email.includes(searchKeyword.value))
  )
})

const totalPages = computed(() => {
  return Math.ceil(filteredUsers.value.length / pageSize.value)
})

const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredUsers.value.slice(start, end)
})

const adminUsersCount = computed(() => {
  return users.value.filter(user => user.role === 'admin').length
})

const editorUsersCount = computed(() => {
  return users.value.filter(user => user.role === 'editor').length
})

// API方法
const fetchUsers = async () => {
  try {
    loading.value = true
    const response = await http.get('/api/users/')
    if (response.data.code === 0) {
      users.value = response.data.data
    } else {
      console.error('获取用户列表失败:', response.data.message)
      alert('获取用户列表失败: ' + response.data.message)
    }
  } catch (error) {
    console.error('获取用户列表失败:', error)
    alert('获取用户列表失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const createUser = async (userData) => {
  try {
    const response = await http.post('/api/users/', userData)
    if (response.data.code === 0) {
      return response.data.data
    } else {
      throw new Error(response.data.message)
    }
  } catch (error) {
    throw error
  }
}

const updateUserData = async (userId, userData) => {
  try {
    const response = await http.put(`/api/users/${userId}/`, userData)
    return response.data
  } catch (error) {
    throw error
  }
}

const deleteUserData = async (userId) => {
  try {
    await http.delete(`/api/users/${userId}/`)
  } catch (error) {
    throw error
  }
}

// 方法
const handleSearch = () => {
  currentPage.value = 1
}

const getRoleLabel = (role) => {
  const roleObj = roles.find(r => r.role === role)
  return roleObj ? roleObj.display_name : role
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const editUser = (user) => {
  editingUser.value = {
    id: user.id,
    username: user.username,
    email: user.email || '',
    role: user.role
  }
  showEditUser.value = true
}

const deleteUser = async (user) => {
  if (user.id === currentUserId.value) {
    alert('不能删除当前登录的用户')
    return
  }

  if (confirm(`确定要删除用户 ${user.username} 吗？此操作不可恢复！`)) {
    try {
      await deleteUserData(user.id)
      await fetchUsers() // 重新获取用户列表
      alert('用户删除成功')
    } catch (error) {
      console.error('删除用户失败:', error)
      alert('删除用户失败，请稍后重试')
    }
  }
}

const addUser = async () => {
  if (!newUser.value.username || !newUser.value.email || !newUser.value.password) {
    alert('请填写完整信息')
    return
  }

  try {
    isSubmitting.value = true
    await createUser({
      username: newUser.value.username,
      email: newUser.value.email,
      password: newUser.value.password,
      role: newUser.value.role
    })

    // 重置表单
    newUser.value = {
      username: '',
      email: '',
      role: 'editor',
      password: ''
    }

    showAddUser.value = false
    await fetchUsers() // 重新获取用户列表
    alert('用户添加成功')
  } catch (error) {
    console.error('添加用户失败:', error)
    alert('添加用户失败: ' + (error.response?.data?.message || error.message || '请稍后重试'))
  } finally {
    isSubmitting.value = false
  }
}

const updateUser = async () => {
  if (!editingUser.value.username || !editingUser.value.email) {
    alert('请填写完整信息')
    return
  }

  try {
    isSubmitting.value = true
    await updateUserData(editingUser.value.id, {
      username: editingUser.value.username,
      email: editingUser.value.email,
      role: editingUser.value.role
    })

    showEditUser.value = false
    await fetchUsers() // 重新获取用户列表
    alert('用户更新成功')
  } catch (error) {
    console.error('更新用户失败:', error)
    alert('更新用户失败: ' + (error.response?.data?.message || error.message || '请稍后重试'))
  } finally {
    isSubmitting.value = false
  }
}

onMounted(() => {
  console.log('UsersView mounted')
  fetchUsers()
})
</script>

<style scoped>
.users-view {
  padding: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e8e8e8;
}

.section-header h3 {
  margin: 0;
  color: #333;
  font-size: 18px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-box input {
  padding: 8px 12px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  width: 250px;
  font-size: 14px;
}

.add-btn {
  padding: 8px 16px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s;
  display: flex;
  align-items: center;
  gap: 4px;
}

.add-btn:hover {
  background: #40a9ff;
}

.user-stats {
  display: flex;
  gap: 32px;
  margin-bottom: 24px;
  padding: 16px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e8e8e8;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: #666;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #1890ff;
}

.table-container {
  background: white;
  border-radius: 8px;
  border: 1px solid #e8e8e8;
  overflow: hidden;
  margin-bottom: 16px;
}

.users-table {
  width: 100%;
  border-collapse: collapse;
}

.users-table th,
.users-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f0f0f0;
}

.users-table th {
  background: #fafafa;
  font-weight: 500;
  color: #666;
  font-size: 14px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #1890ff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: bold;
}

.role-tag,
.status-tag {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.role-tag.admin {
  background: #fff2e8;
  color: #fa8c16;
}

.role-tag.super_admin {
  background: #f6ffed;
  color: #52c41a;
}

.role-tag.user {
  background: #e6f7ff;
  color: #1890ff;
}

.status-tag.active {
  background: #f6ffed;
  color: #52c41a;
}

.status-tag.inactive {
  background: #fff2f0;
  color: #ff4d4f;
}

.action-buttons {
  display: flex;
  gap: 4px;
}

.edit-btn,
.reset-btn,
.status-btn,
.delete-btn {
  padding: 4px 8px;
  border: none;
  border-radius: 3px;
  cursor: pointer;
  font-size: 12px;
  transition: opacity 0.3s;
}

.edit-btn {
  background: #1890ff;
  color: white;
}

.reset-btn {
  background: #fa8c16;
  color: white;
}

.status-btn.active {
  background: #ff4d4f;
  color: white;
}

.status-btn.inactive {
  background: #52c41a;
  color: white;
}

.delete-btn {
  background: #ff4d4f;
  color: white;
}

.edit-btn:hover,
.reset-btn:hover,
.status-btn:hover,
.delete-btn:hover {
  opacity: 0.8;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  padding: 16px;
}

.page-btn {
  padding: 8px 16px;
  border: 1px solid #d9d9d9;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.page-btn:hover:not(:disabled) {
  border-color: #1890ff;
  color: #1890ff;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  color: #666;
  font-size: 14px;
}

/* 模态框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  width: 500px;
  max-width: 90vw;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid #e8e8e8;
}

.modal-header h4 {
  margin: 0;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 4px;
  color: #333;
  font-weight: 500;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  font-size: 14px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #e8e8e8;
}

.cancel-btn {
  padding: 8px 16px;
  border: 1px solid #d9d9d9;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.cancel-btn:hover {
  border-color: #1890ff;
  color: #1890ff;
}

.confirm-btn {
  padding: 8px 16px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s;
}

.confirm-btn:hover {
  background: #40a9ff;
}
</style>`