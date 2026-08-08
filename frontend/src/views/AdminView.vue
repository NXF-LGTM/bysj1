<template>
    <div class="admin-layout">
      <nav class="admin-sidebar">
        <!-- 侧边栏头部 -->
        <div class="sidebar-header">
          <div class="logo-section">
            <div class="logo-icon">🛡️</div>
            <div class="logo-text">
              <h3>Admin</h3>
              <span>管理系统</span>
            </div>
          </div>
        </div>
  
        <!-- 用户信息 -->
        <div class="user-profile">
          <div class="user-avatar">
            <span>{{ userStore.username?.charAt(0)?.toUpperCase() || 'A' }}</span>
          </div>
          <div class="user-info">
            <div class="user-name">{{ userStore.username || 'Admin' }}</div>
            <div class="user-role">超级管理员</div>
          </div>
          <div class="user-status">
            <div class="status-dot active"></div>
          </div>
        </div>
  
        <!-- 导航菜单 -->
        <div class="navigation">
          <div class="nav-section">
            <div class="nav-title">主要功能</div>
            <ul class="nav-menu">
              <li v-for="item in adminMenuItems" :key="item.key" 
                  :class="{ active: currentTab === item.key }"
                  @click="currentTab = item.key">
                <span class="nav-icon">{{ item.icon }}</span>
                <span class="nav-text">{{ item.title }}</span>
                <span class="nav-arrow" v-if="currentTab === item.key">▶</span>
              </li>
            </ul>
          </div>
        </div>
  
        <!-- 侧边栏底部 -->
        <div class="sidebar-footer">
          <button class="footer-btn logout" @click="handleLogout">
            <span class="btn-icon">🚪</span>
            <span>退出登录</span>
          </button>
          <div class="copyright">
            © 2024 Admin System
          </div>
        </div>
      </nav>
  
      <main class="admin-main">
        <!-- 顶部导航栏 -->
        <header class="main-header">
          <div class="breadcrumb">
            <span class="breadcrumb-item">首页</span>
            <span class="breadcrumb-separator">></span>
            <span class="breadcrumb-item current">{{ getCurrentTabTitle() }}</span>
          </div>
          <div class="header-actions">
            <div class="search-box">
              <input type="text" placeholder="搜索..." />
              <span class="search-icon">🔍</span>
            </div>
            <div class="user-menu">
              <div class="user-avatar-small">
                {{ userStore.username?.charAt(0)?.toUpperCase() || 'A' }}
              </div>
              <span class="username">{{ userStore.username }}</span>
              <span class="dropdown-arrow">▼</span>
            </div>
          </div>
        </header>
  
        <!-- 主内容区域 -->
        <div class="main-content">
          <div class="content-wrapper">
            <component :is="currentComponent" v-if="currentComponent" />
          </div>
        </div>
      </main>
    </div>
</template>
  
<script setup>
  import { ref, computed, onMounted, watch, markRaw } from 'vue'
  import { useRouter } from 'vue-router'
  import { useUserStore } from '@/stores/userStore'
  
  // 使用Vite的glob导入功能预加载所有Admin组件
  const adminComponents = import.meta.glob('@/views/Admin*View.vue', { eager: false });
  
  // 存储已加载的组件
  const loadedComponents = ref({});
  
  const router = useRouter();
  const userStore = useUserStore();
  
  const currentTab = ref('');
  
  const topic = '基于神经网络的台风路径与强度变化的数据分析与可视化系统设计与实现';
  
  const menu = [
  { title: 'users', description: '用户管理', icon: '👥' },
  { title: 'dataset', description: '数据集', icon: '🗂️' }
];
  
  const functions = [
  ];
  
  const page = [
];
  
  // 合并所有菜单项
  const menuItems = computed(() => {
    const allItems = [...menu, ...functions, ...page];
    // 根据用户权限过滤菜单项
    return allItems
      .filter(item => userStore.userPermissions.includes(item.title))
      .map(item => ({
        key: item.title,
        title: item.description,
        icon: item.icon,
        component: getComponentName(item.title)
      }));
  });
  
// 别名保持兼容性
const adminMenuItems = computed(() => menuItems.value);

// 将下划线命名转换为驼峰命名
const toCamelCase = (text) => {
  if (!text) return "";
  return text.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join('');
};

// 根据title生成组件路径键
const generateComponentKey = (title) => {
  // 处理下划线命名，转换为驼峰命名
  const camelCaseTitle = toCamelCase(title);
  const componentName = 'Admin' + camelCaseTitle + 'View';
  return `/src/views/${componentName}.vue`;
};

// 动态加载组件
const loadComponent = async (componentName) => {
  try {
    const componentKey = generateComponentKey(componentName);
    
    // 处理下划线命名，转换为驼峰命名
    const camelCaseTitle = toCamelCase(componentName);

    // 尝试多种可能的路径格式
    const possibleKeys = [
      componentKey,
      `@/views/Admin${camelCaseTitle}View.vue`,
      `/src/views/Admin${camelCaseTitle}View.vue`
    ];

    for (const key of possibleKeys) {
      if (adminComponents[key]) {
        const module = await adminComponents[key]();
        loadedComponents.value[componentName] = markRaw(module.default);
        return module.default;
      }
    }

    console.error(`未找到组件: ${componentName}`);
    return null;
  } catch (error) {
    console.error(`加载组件失败 ${componentName}:`, error);
    return null;
  }
};

// 根据菜单项标题获取对应的组件名称
const getComponentName = (title) => {
  // 处理下划线命名，转换为驼峰命名
  const camelCaseTitle = toCamelCase(title);
  // 动态生成组件名：Admin + 驼峰命名 + View
  return 'Admin' + camelCaseTitle + 'View'
}
  
  // 获取当前选中项对应的组件
  const currentComponent = computed(() => {
    return loadedComponents.value[currentTab.value];
  });
  
  // 监听currentTab变化，动态加载组件
  watch(currentTab, async (newValue, oldValue) => {
    if (newValue && !loadedComponents.value[newValue]) {
      const component = await loadComponent(newValue);
      if (component) {
        // 强制触发响应式更新
        loadedComponents.value = { ...loadedComponents.value };
      }
    }
  });
  
  // 初始化管理页面
  onMounted(async () => {
    // 确保用户有基本权限访问管理页面
    if (userStore.userPermissions.length === 0) {
      // 设置管理员默认权限
      userStore.setUserPermissions(['users', 'dataset']);
    } else {
      // 移除已删除的菜单项权限
      const validPermissions = userStore.userPermissions.filter(perm => 
        ['users', 'dataset'].includes(perm)
      );
      if (validPermissions.length !== userStore.userPermissions.length) {
        userStore.setUserPermissions(validPermissions);
      }
    }
  
    // 设置默认选中为菜单列表的第一个项目
    if (menuItems.value.length > 0) {
      currentTab.value = menuItems.value[0].key
      // 加载默认组件
      await loadComponent(currentTab.value);
      // 强制触发响应式更新
      loadedComponents.value = { ...loadedComponents.value };
    }
  })
  
  const getCurrentTabTitle = () => {
    const item = menuItems.value.find(item => item.key === currentTab.value)
    return item ? item.title : '管理面板'
  }
  
  const handleLogout = () => {
    userStore.logout()
    router.push('/login')
  }
</script>

<style scoped>
/* 整体布局 */
.admin-layout {
    height: 100vh;
    display: flex;
    background: #f8f9fa;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  }
  
  /* 侧边栏 */
  .admin-sidebar {
    width: 280px;
    background: #2c3e50;
    color: white;
    display: flex;
    flex-direction: column;
    box-shadow: 2px 0 10px rgba(0, 0, 0, 0.1);
    z-index: 1000;
  }
  
  /* 侧边栏头部 */
  .sidebar-header {
    padding: 24px 20px;
    border-bottom: 1px solid #34495e;
  }
  
  .logo-section {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  
  .logo-icon {
    font-size: 28px;
    background: linear-gradient(135deg, #3498db, #2980b9);
    width: 45px;
    height: 45px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
  }
  
  .logo-text h3 {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
    color: white;
  }
  
  .logo-text span {
    font-size: 12px;
    color: #bdc3c7;
    font-weight: 400;
  }
  
  /* 用户信息 */
  .user-profile {
    padding: 20px;
    background: linear-gradient(135deg, #34495e, #2c3e50);
    border-bottom: 1px solid #34495e;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  
  .user-avatar {
    width: 50px;
    height: 50px;
    border-radius: 50%;
    background: linear-gradient(135deg, #3498db, #2980b9);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: 700;
    color: white;
    box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
  }
  
  .user-info {
    flex: 1;
  }
  
  .user-name {
    font-size: 16px;
    font-weight: 600;
    color: white;
    margin-bottom: 4px;
  }
  
  .user-role {
    font-size: 12px;
    color: #bdc3c7;
    background: rgba(52, 152, 219, 0.2);
    padding: 2px 8px;
    border-radius: 12px;
    display: inline-block;
  }
  
  .user-status {
    display: flex;
    align-items: center;
  }
  
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #2ecc71;
    box-shadow: 0 0 8px rgba(46, 204, 113, 0.5);
  }
  
  .status-dot.active {
    animation: pulse 2s infinite;
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
  
  /* 导航区域 */
  .navigation {
    flex: 1;
    padding: 20px 0;
    overflow-y: auto;
  }
  
  .nav-section {
    margin-bottom: 20px;
  }
  
  .nav-title {
    padding: 0 20px 12px;
    font-size: 12px;
    color: #7f8c8d;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 600;
  }
  
  .nav-menu {
    list-style: none;
    padding: 0;
    margin: 0;
  }
  
  .nav-menu li {
    margin: 4px 12px;
    padding: 12px 16px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    gap: 12px;
    position: relative;
  }
  
  .nav-menu li:hover:not(.active) {
    background: rgba(52, 152, 219, 0.1);
    transform: translateX(4px);
  }
  
  .nav-menu li.active {
    background: linear-gradient(135deg, #3498db, #2980b9);
    color: white;
    box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
    transform: translateX(4px);
  }
  
  .nav-icon {
    font-size: 18px;
    width: 24px;
    text-align: center;
  }
  
  .nav-text {
    font-size: 14px;
    font-weight: 500;
    flex: 1;
  }
  
  .nav-arrow {
    font-size: 10px;
    color: rgba(255, 255, 255, 0.8);
    margin-left: auto;
  }
  
  /* 侧边栏底部 */
  .sidebar-footer {
    padding: 20px;
    border-top: 1px solid #34495e;
    background: rgba(0, 0, 0, 0.1);
  }
  
  .footer-btn {
    width: 100%;
    padding: 12px 16px;
    margin-bottom: 8px;
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #bdc3c7;
    border-radius: 8px;
    cursor: pointer;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.3s ease;
  }
  
  .footer-btn:hover {
    background: rgba(255, 255, 255, 0.1);
    color: white;
    transform: translateY(-1px);
  }
  
  .footer-btn.logout:hover {
    background: rgba(231, 76, 60, 0.1);
    border-color: #e74c3c;
    color: #e74c3c;
  }
  
  .btn-icon {
    font-size: 16px;
  }
  
  .copyright {
    text-align: center;
    font-size: 12px;
    color: #7f8c8d;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid #34495e;
  }
  
  /* 主内容区域 */
  .admin-main {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  
  /* 顶部导航栏 */
  .main-header {
    height: 70px;
    background: white;
    border-bottom: 1px solid #e9ecef;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 30px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
    z-index: 100;
  }
  
  /* 面包屑导航 */
  .breadcrumb {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
  }
  
  .breadcrumb-item {
    color: #6c757d;
    transition: color 0.3s ease;
  }
  
  .breadcrumb-item.current {
    color: #2c3e50;
    font-weight: 600;
  }
  
  .breadcrumb-separator {
    color: #adb5bd;
  }
  
  /* 头部操作区域 */
  .header-actions {
    display: flex;
    align-items: center;
    gap: 20px;
  }
  
  .search-box {
    position: relative;
    display: flex;
    align-items: center;
  }
  
  .search-box input {
    width: 250px;
    padding: 10px 40px 10px 16px;
    border: 1px solid #e9ecef;
    border-radius: 25px;
    background: #f8f9fa;
    font-size: 14px;
    transition: all 0.3s ease;
  }
  
  .search-box input:focus {
    outline: none;
    border-color: #3498db;
    background: white;
    box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
  }
  
  .search-icon {
    position: absolute;
    right: 16px;
    color: #6c757d;
    font-size: 16px;
    pointer-events: none;
  }
  
  /* 用户菜单 */
  .user-menu {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 16px;
    border-radius: 25px;
    background: #f8f9fa;
    cursor: pointer;
    transition: all 0.3s ease;
  }
  
  .user-menu:hover {
    background: #e9ecef;
  }
  
  .user-avatar-small {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: linear-gradient(135deg, #3498db, #2980b9);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    color: white;
  }
  
  .username {
    font-size: 14px;
    font-weight: 500;
    color: #2c3e50;
  }
  
  .dropdown-arrow {
    font-size: 10px;
    color: #6c757d;
  }
  
  /* 主内容 */
  .main-content {
    flex: 1;
    overflow: hidden;
    background: #f8f9fa;
  }
  
  .content-wrapper {
    height: 100%;
    padding: 30px;
    overflow-y: auto;
  }
  
  /* 响应式设计 */
  @media (max-width: 1200px) {
    .admin-sidebar {
      width: 240px;
    }
    
    .search-box input {
      width: 200px;
    }
  }
  
  @media (max-width: 768px) {
    .admin-sidebar {
      width: 220px;
    }
    
    .main-header {
      padding: 0 20px;
    }
    
    .header-actions {
      gap: 12px;
    }
    
    .search-box input {
      width: 160px;
    }
    
    .user-menu .username {
      display: none;
    }
    
    .content-wrapper {
      padding: 20px;
    }
  }
  
  @media (max-width: 576px) {
    .admin-layout {
      flex-direction: column;
    }
    
    .admin-sidebar {
      width: 100%;
      height: auto;
      max-height: 200px;
      overflow-y: auto;
    }
    
    .navigation {
      padding: 10px 0;
    }
    
    .nav-menu {
      display: flex;
      overflow-x: auto;
      padding: 0 12px;
    }
    
    .nav-menu li {
      margin: 0 4px;
      min-width: 120px;
      flex-shrink: 0;
    }
    
    .sidebar-footer {
      display: none;
    }
    
    .main-header {
      height: 60px;
      padding: 0 16px;
    }
    
    .breadcrumb {
      font-size: 12px;
    }
    
    .search-box {
      display: none;
    }
    
    .content-wrapper {
      padding: 16px;
    }
  }
</style>