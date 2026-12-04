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
            © 2026 Admin System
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

  // 使用相对路径 glob 导入所有 Admin 组件和 Home 组件
  const adminComponents = import.meta.glob('./Admin*View.vue', { eager: false });
  const homeComponents = import.meta.glob('./Home*View.vue', { eager: false });

  // 存储已加载的组件
  const loadedComponents = ref({});

  const router = useRouter();
  const userStore = useUserStore();

  const currentTab = ref('');

  const menu = [
    { title: 'model_evaluation', description: '模型评估', icon: '📉' },
    { title: 'analysis', description: '数据分析', icon: '📊' },
    { title: 'dataset', description: '数据集管理', icon: '🗂️' },
    { title: 'users', description: '用户管理', icon: '👥' },
    { title: 'predict_result', description: '预测结果展示', icon: '🌀' }
  ];

  const functions = [];
  const page = [];

  // 合并所有菜单项
  const menuItems = computed(() => {
    const allItems = [...menu, ...functions, ...page];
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

  // Admin 专用菜单项（使用 Admin 前缀组件）
  const adminOnlyKeys = ['users', 'dataset'];

  // 根据菜单项标题获取对应的组件名称
  const getComponentName = (title) => {
    const camelCaseTitle = toCamelCase(title);
    const prefix = adminOnlyKeys.includes(title) ? 'Admin' : 'Home';
    return prefix + camelCaseTitle + 'View';
  };

  // 从 glob 返回的模块映射中按文件名匹配加载器
  const findComponentLoader = (componentName) => {
    const filename = componentName + '.vue';
    const allComponents = { ...adminComponents, ...homeComponents };
    for (const [key, loader] of Object.entries(allComponents)) {
      if (key.endsWith('/' + filename) || key === './' + filename) {
        return loader;
      }
    }
    return null;
  };

  // 动态加载组件（参数是 title key，如 'users'，内部转为组件名 'AdminUsersView'）
  const loadComponent = async (titleKey) => {
    const componentName = getComponentName(titleKey);
    try {
      const loader = findComponentLoader(componentName);
      if (loader) {
        const module = await loader();
        loadedComponents.value[titleKey] = markRaw(module.default);
        return module.default;
      }
      console.error(`未找到组件: ${componentName} (key: ${titleKey})`);
      return null;
    } catch (error) {
      console.error(`加载组件失败 ${componentName}:`, error);
      return null;
    }
  };

  // 获取当前选中项对应的组件
  const currentComponent = computed(() => {
    return loadedComponents.value[currentTab.value];
  });

  // 监听 currentTab 变化，动态加载组件
  watch(currentTab, async (newValue, oldValue) => {
    if (newValue && !loadedComponents.value[newValue]) {
      const component = await loadComponent(newValue);
      if (component) {
        loadedComponents.value = { ...loadedComponents.value };
      }
    }
  });

  // 初始化管理页面
  onMounted(async () => {
    if (menuItems.value.length > 0) {
      currentTab.value = menuItems.value[0].key;
      await loadComponent(currentTab.value);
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
  background: #f8fafc;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

/* 侧边栏 */
.admin-sidebar {
  width: 260px;
  background: #fff;
  border-right: 1px solid #e8ecf1;
  color: #334155;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-header {
  padding: 24px 20px 20px;
  border-bottom: 1px solid #f1f5f9;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo-icon {
  font-size: 26px;
}

.logo-text h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #4338ca;
}

.logo-text span {
  font-size: 12px;
  color: #a5b4fc;
}

/* 用户信息 */
.user-profile {
  padding: 14px 20px;
  border-bottom: 1px solid #f1f5f9;
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #eef2ff;
  color: #4338ca;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #334155;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 11px;
  color: #a5b4fc;
  background: #eef2ff;
  padding: 1px 8px;
  border-radius: 10px;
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
  background: #a3e635;
}

/* 导航 */
.navigation {
  flex: 1;
  padding: 12px 0;
  overflow-y: auto;
}

.nav-title {
  padding: 0 20px 10px;
  font-size: 11px;
  color: #94a3b8;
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
  margin: 2px 12px;
  padding: 10px 14px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: #64748b;
  transition: all 0.15s;
}

.nav-menu li:hover {
  background: #f1f5f9;
  color: #334155;
}

.nav-menu li.active {
  background: #eef2ff;
  color: #4338ca;
  font-weight: 500;
}

.nav-icon {
  font-size: 18px;
}

.nav-text {
  flex: 1;
}

.nav-arrow {
  font-size: 10px;
  opacity: 0.5;
}

/* 侧边栏底部 */
.sidebar-footer {
  padding: 14px 16px;
  border-top: 1px solid #f1f5f9;
}

.footer-btn {
  width: 100%;
  padding: 9px 14px;
  margin-bottom: 6px;
  background: #f8fafc;
  border: 1px solid #e8ecf1;
  border-radius: 8px;
  color: #94a3b8;
  cursor: pointer;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.15s;
}

.footer-btn:hover {
  background: #f1f5f9;
  color: #64748b;
}

.footer-btn.home:hover {
  background: #eef2ff;
  border-color: #c7d2fe;
  color: #4338ca;
}

.footer-btn.logout:hover {
  background: #fef2f2;
  border-color: #fecaca;
  color: #ef4444;
}

.btn-icon { font-size: 14px; }

/* 主内容 */
.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
}

.main-header {
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #e8ecf1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  flex-shrink: 0;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.breadcrumb-item {
  color: #94a3b8;
}

.breadcrumb-item.current {
  color: #334155;
  font-weight: 500;
}

.breadcrumb-separator {
  color: #cbd5e1;
}

/* 头部操作 */
.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.search-box input {
  width: 220px;
  padding: 8px 36px 8px 14px;
  border: 1px solid #e8ecf1;
  border-radius: 8px;
  background: #f8fafc;
  font-size: 13px;
  transition: all 0.15s;
}

.search-box input:focus {
  outline: none;
  border-color: #c7d2fe;
  background: #fff;
  box-shadow: 0 0 0 3px rgba(199, 210, 254, 0.2);
}

.search-icon {
  position: absolute;
  right: 12px;
  color: #cbd5e1;
  font-size: 14px;
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 14px;
  border-radius: 8px;
  background: #f8fafc;
  cursor: pointer;
  font-size: 13px;
  color: #64748b;
  border: 1px solid transparent;
  transition: all 0.15s;
}

.user-menu:hover {
  background: #f1f5f9;
  border-color: #e8ecf1;
}

.user-avatar-small {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #eef2ff;
  color: #4338ca;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
}

.username { font-weight: 500; }

.dropdown-arrow { font-size: 9px; color: #cbd5e1; }

/* 内容区 */
.main-content {
  flex: 1;
  overflow: hidden;
}

.content-wrapper {
  height: 100%;
  padding: 24px 28px;
  overflow-y: auto;
}

/* 响应式 */
@media (max-width: 768px) {
  .admin-sidebar { width: 220px; }
  .search-box input { width: 160px; }
  .content-wrapper { padding: 20px; }
}

@media (max-width: 576px) {
  .admin-layout { flex-direction: column; }
  .admin-sidebar { width: 100%; max-height: 200px; }
  .nav-menu { display: flex; overflow-x: auto; padding: 0 12px; gap: 4px; }
  .nav-menu li { margin: 0; white-space: nowrap; flex-shrink: 0; }
  .sidebar-footer { display: none; }
  .search-box { display: none; }
  .content-wrapper { padding: 14px; }
}
</style>