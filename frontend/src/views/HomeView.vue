<template>
  <div class="home-layout">
    <!-- 左侧导航栏 -->
    <nav class="home-sidebar">
      <div class="sidebar-brand">
        <span class="brand-icon">🌪️</span>
        <h3>台风预测系统</h3>
      </div>

      <div class="sidebar-user">
        <div class="user-avatar">{{ userStore.username?.charAt(0)?.toUpperCase() || 'U' }}</div>
        <span class="user-name">{{ userStore.username || '用户' }}</span>
      </div>

      <ul class="nav-menu">
        <li v-for="item in menuItems" :key="item.title"
            :class="{ active: current === item.title }"
            @click="current = item.title">
          <span class="nav-icon">{{ item.icon }}</span>
          <span>{{ item.description }}</span>
        </li>
      </ul>

      <div class="sidebar-footer">
        <button class="logout-btn" @click="handleLogout">
          <span>🚪</span> 退出登录
        </button>
      </div>
    </nav>

    <!-- 右侧主内容 -->
    <main class="home-main">
      <div class="main-content">
        <!-- 动态组件 -->
        <div class="component-wrapper" v-if="currentComponent">
          <span class="component-title">{{ getCurrentTitle() }}</span>
          <component :is="currentComponent" />
        </div>

        <!-- 加载状态 -->
        <div v-if="current && !currentComponent" class="loading-container">
          <div class="loading-spinner"></div>
          <p>正在加载...</p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, shallowRef, onMounted, watch, markRaw } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";

// 存储已加载的组件 - 使用shallowRef避免组件被深度响应式化
const loadedComponents = shallowRef({});

const menu = [
  { title: 'analysis', description: '数据分析', icon: '📊' },
  { title: 'predict_result', description: '预测结果展示', icon: '🌀' },
  { title: 'model_evaluation', description: '模型评估', icon: '📉' }
];

const functions = [
];

const page = [
];

// 使用Vite的glob导入功能预加载所有Home组件
const homeComponents = import.meta.glob('./Home*View.vue', { eager: false });

// 使用Vite的glob导入功能预加载所有Page组件
const pageComponents = import.meta.glob('./Page*View.vue', { eager: false });

const userStore = useUserStore();

// 合并 menu 和 functions 数组
const menuItems = computed(() => {
  const allItems = [...menu, ...functions, ...page];
  // 根据用户权限过滤菜单项
  return allItems.filter(item => userStore.userPermissions.includes(item.title));
});

// 将下划线命名转换为驼峰命名
const toCamelCase = (text) => {
  if (!text) return "";
  return text.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join('');
};

// 根据title生成Home组件名（驼峰）
const getComponentName = (title) => {
  const camelCaseTitle = toCamelCase(title);
  return 'Home' + camelCaseTitle + 'View';
};

// 从 glob 返回的模块映射中按文件名匹配加载器
const findLoader = (componentName) => {
  const filename = componentName + '.vue';
  for (const components of [homeComponents, pageComponents]) {
    for (const [key, loader] of Object.entries(components)) {
      if (key.endsWith('/' + filename) || key === './' + filename) {
        return loader;
      }
    }
  }
  return null;
};

// 动态加载组件（参数是 title key，如 'analysis'，内部转为组件名 'HomeAnalysisView'）
const loadComponent = async (titleKey) => {
  const componentName = getComponentName(titleKey);
  try {
    const loader = findLoader(componentName);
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
  return loadedComponents.value[current.value];
});

const router = useRouter();

// 默认选中第一个菜单项，不再显示欢迎页
const current = ref("");

// 监听current变化，动态加载组件
watch(current, async (newValue) => {
  if (newValue && !loadedComponents.value[newValue]) {
    const component = await loadComponent(newValue);
    if (component) {
      loadedComponents.value = { ...loadedComponents.value };
    }
  }
});

// 获取当前页面标题
const getCurrentTitle = () => {
  if (!current.value) return '';
  const item = menuItems.value.find(item => item.title === current.value);
  return item ? item.description : '';
};

// 挂载后自动加载第一个菜单项
onMounted(async () => {
  if (menuItems.value.length > 0) {
    const firstKey = menuItems.value[0].title;
    current.value = firstKey;
    await loadComponent(firstKey);
    loadedComponents.value = { ...loadedComponents.value };
  }
});



const handleLogout = () => {
  userStore.logout();
  router.push('/login');
};

</script>

<style scoped>
/* ========== 台风主题·风暴蓝灰 ========== */
.home-layout {
  display: flex;
  height: 100vh;
  background: #f2f4f8;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: #3b4252;
  letter-spacing: 0.01em;
}

/* ========== 左侧导航 ========== */
.home-sidebar {
  width: 248px;
  background: linear-gradient(180deg, #f8f9fc 0%, #f0f2f7 100%);
  border-right: 1px solid #dde3ec;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-brand {
  padding: 28px 22px 22px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid #e8ecf3;
}

.brand-icon {
  font-size: 28px;
  filter: drop-shadow(0 2px 4px rgba(60, 100, 160, 0.12));
}

.sidebar-brand h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  color: #2e3a4d;
  letter-spacing: 0.03em;
}

.sidebar-user {
  padding: 16px 22px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid #e8ecf3;
}

.user-avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: linear-gradient(135deg, #dce8f6, #c0d6f0);
  color: #355d8c;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(60, 100, 160, 0.1);
}

.user-name {
  font-size: 13px;
  color: #5c6a7d;
  font-weight: 500;
}

/* 导航菜单 */
.nav-menu {
  flex: 1;
  list-style: none;
  padding: 16px 14px;
  margin: 0;
}

.nav-menu li {
  padding: 11px 16px;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13.5px;
  color: #69758a;
  margin-bottom: 4px;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 450;
}

.nav-menu li:hover {
  background: #e8edf5;
  color: #4a5568;
}

.nav-menu li.active {
  background: #e3ebf6;
  color: #3568a0;
  font-weight: 550;
  box-shadow: inset 0 0 0 1px rgba(60, 120, 200, 0.1), 0 1px 4px rgba(60, 100, 160, 0.06);
}

.nav-icon {
  font-size: 18px;
}

/* 底部退出 */
.sidebar-footer {
  padding: 16px 18px;
  border-top: 1px solid #e8ecf3;
}

.logout-btn {
  width: 100%;
  padding: 10px 16px;
  background: transparent;
  border: 1px solid #dde3ec;
  border-radius: 10px;
  color: #99a3b3;
  cursor: pointer;
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all 0.2s;
  letter-spacing: 0.02em;
}

.logout-btn:hover {
  background: #fdf2f2;
  border-color: #f0c8c8;
  color: #dc6363;
}

/* ========== 右侧主内容 ========== */
.home-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
  background: #f2f4f8;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 32px 44px;
}

/* ========== 组件区域 ========== */
.component-wrapper {
  height: 100%;
}

.component-title {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #7b8aa0;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #e3e8f2;
}

/* ========== 加载 ========== */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  gap: 14px;
  color: #99a3b3;
  font-size: 13px;
}

.loading-spinner {
  width: 34px;
  height: 34px;
  border: 3px solid #e3e8f2;
  border-top: 3px solid #4a8bc2;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* ========== 响应式 ========== */
@media (max-width: 768px) {
  .home-sidebar { width: 210px; }
  .main-content { padding: 24px 22px; }
}

@media (max-width: 576px) {
  .home-layout { flex-direction: column; }
  .home-sidebar {
    width: 100%;
    flex-direction: row;
    align-items: center;
    padding: 8px 14px;
    border-right: none;
    border-bottom: 1px solid #dde3ec;
  }
  .sidebar-brand { padding: 0; border-bottom: none; }
  .sidebar-brand h3 { font-size: 13px; }
  .sidebar-user, .nav-menu, .sidebar-footer { display: none; }
  .home-main { height: 0; }
}
</style>