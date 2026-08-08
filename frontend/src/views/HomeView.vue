<template>
  <div class="app-layout">
    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 顶部标题栏 -->
      <header class="content-header" v-if="current">
        <div class="header-content">
          <button class="back-btn" @click="current = null">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="m15 18-6-6 6-6" />
            </svg>
          </button>
          <h1 class="page-title">{{menuItems.find(item => item.title === current)?.description || '主页'}}</h1>
        </div>
      </header>

      <!-- 主页内容 -->
      <div class="content-body" v-if="!current">
        <div class="welcome-section">
          <div class="welcome-content">
            <h1 class="welcome-title">{{ topic }}</h1>
            <p class="welcome-subtitle">智能数据分析与机器学习平台</p>

            <!-- 功能卡片网格 -->
            <div class="feature-grid">
              <div class="feature-card" v-for="item in menuItems.slice(0, 4)" :key="item.title"
                @click="current = item.title">
                <div class="card-icon">{{ item.icon }}</div>
                <h3 class="card-title">{{ item.description }}</h3>
                <p class="card-description">点击开始使用</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 动态组件内容 -->
      <div class="component-wrapper" v-if="currentComponent">
        <component :is="currentComponent" />
      </div>

      <!-- 加载状态 -->
      <div v-if="current && !currentComponent" class="loading-container">
        <div class="loading-spinner"></div>
        <p class="loading-text">正在加载组件...</p>
      </div>
    </main>

    <!-- 用户控制区 - 右上角 -->
    <div class="user-control-area-top-right">
      <div class="user-avatar" :title="userStore.username || '用户'">
        {{ userStore.username ? userStore.username.charAt(0).toUpperCase() : "U" }}
        <div class="user-dropdown">
          <button class="dropdown-item logout" @click="handleLogout">
            <span class="dropdown-icon">🚪</span>
            <span>退出登录</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, shallowRef, onMounted, watch, markRaw, nextTick } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";

const topic = '基于LSTM的台风路径与强度分析及预测系统设计与实现';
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
const homeComponents = import.meta.glob('@/views/Home*View.vue', { eager: false });

// 使用Vite的glob导入功能预加载所有Page组件
const pageComponents = import.meta.glob('@/views/Page*View.vue', { eager: false });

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

// 根据title生成组件路径键
const generateComponentKey = (title) => {
  // 处理下划线命名，转换为驼峰命名
  const camelCaseTitle = toCamelCase(title);
  const componentName = 'Home' + camelCaseTitle + 'View';
  return `/src/views/${componentName}.vue`;
};

// 动态加载组件 - 简化版本
const loadComponent = async (componentName) => {
  try {
    const componentKey = generateComponentKey(componentName);
    const camelCaseTitle = toCamelCase(componentName);

    // 尝试多种可能的路径格式（包括下划线命名和驼峰命名）
    const possibleKeys = [
      componentKey,
      `@/views/Home${camelCaseTitle}View.vue`,
      `/src/views/Home${camelCaseTitle}View.vue`,
      // 保留原有的简单首字母大写方式（向后兼容）
      `@/views/Home${componentName.charAt(0).toUpperCase() + componentName.slice(1)}View.vue`,
      `/src/views/Home${componentName.charAt(0).toUpperCase() + componentName.slice(1)}View.vue`
    ];

    for (const key of possibleKeys) {
      if (homeComponents[key]) {
        const module = await homeComponents[key]();
        loadedComponents.value[componentName] = markRaw(module.default);
        return module.default;
      }
    }

    for (const key of possibleKeys) {
      if (pageComponents[key]) {
        const module = await pageComponents[key]();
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

// 获取当前选中项对应的组件
const currentComponent = computed(() => {
  return loadedComponents.value[current.value];
});

// 动态设置current为第一个menuItems的title
const current = ref("");
const showNav = ref(false);
const router = useRouter();

// 监听current变化，动态加载组件
watch(current, async (newValue, oldValue) => {
  if (!loadedComponents.value[newValue]) {
    const component = await loadComponent(newValue);
    if (component) {
      // 强制触发响应式更新
      loadedComponents.value = { ...loadedComponents.value };
    }
  }
});

// 组件挂载后初始化
onMounted(async () => {
  // 获取所有可用的菜单项
  const allItems = [...menu, ...functions, ...page];
  const availableTitles = allItems.map(item => item.title);
  
  // 如果权限为空，或者权限不包含所有可用的项，则更新权限
  // 这样可以确保functions等新添加的项能够显示
  if (userStore.userPermissions.length === 0 || 
      !availableTitles.every(title => userStore.userPermissions.includes(title))) {
    userStore.setUserPermissions(availableTitles);
  }

  // 等待menuItems更新后，设置current为第一个menuItems的title
  // 使用nextTick确保computed属性已更新
  await nextTick();
  
  if (menuItems.value.length > 0) {
    if (!current.value) {
      current.value = menuItems.value[0].title;
    }
    
    // 加载对应的组件
    await loadComponent(current.value);
    // 强制触发响应式更新
    loadedComponents.value = { ...loadedComponents.value };
  }
});



const handleLogout = () => {
  userStore.logout();
  router.push('/login');
};

const goToAdmin = () => {
  router.push('/admin');
};
</script>

<style scoped>

/* 主布局 */
.app-layout {
  display: flex;
  height: 100vh;
  background: linear-gradient(135deg, #e6f3ff 0%, #d4f0f7 25%, #c8e6f0 50%, #b8d9e8 75%, #c8e6f0 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  color: #2d3748;
  animation: backgroundShift 10s ease-in-out infinite;
}

@keyframes backgroundShift {
  0%, 100% { background: linear-gradient(135deg, #e6f3ff 0%, #d4f0f7 25%, #c8e6f0 50%, #b8d9e8 75%, #c8e6f0 100%); }
  50% { background: linear-gradient(135deg, #c8e6f0 0%, #b8d9e8 25%, #d4f0f7 50%, #e6f3ff 75%, #d4f0f7 100%); }
}

/* 主内容区域 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  margin-top: 50px; /* 为顶部导航留出空间 */
}

.main-content::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(circle at 20% 80%, rgba(72, 187, 120, 0.08) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(104, 211, 145, 0.08) 0%, transparent 50%);
  pointer-events: none;
  z-index: 1;
}

/* 内容头部 */
.content-header {
  padding: 20px 24px;
  border-bottom: 2px solid rgba(72, 187, 120, 0.2);
  background: linear-gradient(90deg, rgba(45, 55, 72, 0.9), rgba(74, 85, 104, 0.9));
  backdrop-filter: blur(10px);
  position: relative;
  z-index: 10;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  padding: 20px;
  background: linear-gradient(90deg, rgba(230, 243, 255, 0.95), rgba(212, 240, 247, 0.9));
  border-bottom: 1px solid rgba(72, 187, 120, 0.3);
  backdrop-filter: blur(20px) saturate(180%);
  box-shadow: 0 4px 20px rgba(72, 187, 120, 0.2);
  min-height: 80px;
}



.back-btn {
  position: absolute;
  left: 20px;
  top: 50%;
  transform: translateY(-50%);
  width: 45px;
  height: 45px;
  background: linear-gradient(135deg, #48bb78, #68d391);
  border: 2px solid rgba(255, 255, 255, 0.8);
  border-radius: 50%;
  color: #ffffff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 0 15px rgba(72, 187, 120, 0.4);
  z-index: 3;
}

.back-btn:hover {
  transform: scale(1.1) rotate(-10deg);
  box-shadow: 0 0 25px rgba(72, 187, 120, 0.6);
}

.page-title {
  font-size: 28px;
  font-weight: 800;
  margin: 0;
  color: #2d3748;
  text-shadow: 
    0 0 15px rgba(72, 187, 120, 0.5),
    0 0 30px rgba(104, 211, 145, 0.4);
  background: linear-gradient(45deg, #38a169, #48bb78, #68d391);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-align: center;
  letter-spacing: 2px;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  z-index: 2;
}

/* 内容主体 */
.content-body {
  flex: 1;
  overflow-y: auto;
  padding: 40px 24px;
  padding-bottom: 60px; /* 为底部导航栏留出额外空间 */
  position: relative;
  z-index: 10;
}

.welcome-section {
  max-width: 800px;
  margin: 0 auto;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 200px);
  padding: 60px 20px;
}

.welcome-content {
  width: 100%;
}

.welcome-title {
  font-size: 3rem;
  font-weight: 800;
  margin-bottom: 16px;
  background: linear-gradient(45deg, #38a169, #48bb78, #68d391, #9ae6b4, #b8d9e8);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 30px rgba(72, 187, 120, 0.3);
  animation: titleGlow 4s ease-in-out infinite;
}

@keyframes titleGlow {
  0%, 100% { 
    filter: drop-shadow(0 0 10px rgba(72, 187, 120, 0.4));
  }
  50% { 
    filter: drop-shadow(0 0 20px rgba(72, 187, 120, 0.6)) drop-shadow(0 0 30px rgba(104, 211, 145, 0.4));
  }
}

.welcome-subtitle {
  font-size: 1.2rem;
  color: rgba(45, 55, 72, 0.9);
  margin-bottom: 40px;
  text-shadow: 0 0 5px rgba(72, 187, 120, 0.3);
}

/* 功能卡片网格 */
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 30px;
  max-width: 800px;
  margin: 0 auto;
}

.feature-card {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(230, 243, 255, 0.8));
  border: 2px solid;
  border-image: linear-gradient(45deg, #48bb78, #68d391, #9ae6b4) 1;
  border-radius: 20px;
  padding: 32px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(10px);
  box-shadow: 
    0 10px 30px rgba(72, 187, 120, 0.2),
    0 0 20px rgba(72, 187, 120, 0.2);
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(72, 187, 120, 0.3), transparent);
  transition: left 0.8s ease;
}

.feature-card:hover::before {
  left: 100%;
}

.feature-card::after {
  content: '';
  position: absolute;
  top: -2px;
  left: -2px;
  right: -2px;
  bottom: -2px;
  background: linear-gradient(45deg, #48bb78, #68d391, #9ae6b4, #b8d9e8);
  border-radius: 20px;
  z-index: -1;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.feature-card:hover::after {
  opacity: 1;
}

.feature-card:hover {
  transform: translateY(-10px) scale(1.02);
  box-shadow: 
    0 20px 60px rgba(72, 187, 120, 0.3),
    0 0 40px rgba(72, 187, 120, 0.4),
    0 0 80px rgba(104, 211, 145, 0.3);
}

.card-icon {
  font-size: 3rem;
  margin-bottom: 16px;
  transition: all 0.3s ease;
  filter: drop-shadow(0 0 10px rgba(72, 187, 120, 0.4));
}

.feature-card:hover .card-icon {
  transform: scale(1.2) rotate(10deg);
  filter: drop-shadow(0 0 20px rgba(72, 187, 120, 0.6));
}

.card-title {
  font-size: 1.25rem;
  font-weight: 700;
  margin-bottom: 8px;
  color: #2d3748;
  text-shadow: 0 0 10px rgba(72, 187, 120, 0.3);
}

.card-description {
  font-size: 0.9rem;
  color: rgba(45, 55, 72, 0.8);
  margin: 0;
  text-shadow: 0 0 5px rgba(72, 187, 120, 0.2);
}

/* 组件包装器 */
.component-wrapper {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 24px;
  padding-bottom: 40px; /* 额外的底部内边距 */
  position: relative;
  z-index: 10;
}

/* 加载状态 */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  gap: 16px;
  position: relative;
  z-index: 10;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 255, 255, 0.1);
  border-top: 4px solid #48bb78;
  border-right: 4px solid #68d391;
  border-bottom: 4px solid #9ae6b4;
  border-left: 4px solid #38a169;
  border-radius: 50%;
  animation: elegantSpin 2s linear infinite;
  box-shadow: 
    0 0 20px rgba(72, 187, 120, 0.4),
    0 0 40px rgba(104, 211, 145, 0.2);
}

@keyframes elegantSpin {
  0% { 
    transform: rotate(0deg);
    filter: hue-rotate(0deg);
  }
  100% { 
    transform: rotate(360deg);
    filter: hue-rotate(45deg);
  }
}

.loading-text {
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
  margin: 0;
  text-shadow: 0 0 10px rgba(66, 153, 225, 0.6);
  animation: textPulse 2s ease-in-out infinite;
}

@keyframes textPulse {
  0%, 100% { opacity: 0.8; }
  50% { opacity: 1; }
}



/* 用户控制区 - 右上角 */
.user-control-area-top-right {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 999;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-avatar {
  position: relative;
  width: 60px;
  height: 60px;
  background: rgba(255, 255, 255, 0.9);
  border: 2px solid rgba(72, 187, 120, 0.4);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 20px;
  color: #2d3748;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(20px) saturate(180%);
  box-shadow: 
    0 8px 25px rgba(72, 187, 120, 0.2),
    0 0 20px rgba(72, 187, 120, 0.3),
    inset 0 1px 0 rgba(255, 255, 255, 0.8);
}

.user-avatar:hover {
  transform: scale(1.1);
  border-color: rgba(72, 187, 120, 0.7);
  background: rgba(230, 243, 255, 0.95);
  box-shadow: 
    0 12px 35px rgba(72, 187, 120, 0.3),
    0 0 30px rgba(72, 187, 120, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
}

.user-dropdown {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 15px;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(72, 187, 120, 0.4);
  border-radius: 12px;
  min-width: 180px;
  opacity: 0;
  visibility: hidden;
  transform: translateY(-10px);
  transition: all 0.3s ease;
  backdrop-filter: blur(20px) saturate(180%);
  box-shadow: 
    0 8px 32px rgba(72, 187, 120, 0.3),
    0 0 20px rgba(72, 187, 120, 0.2);
  overflow: hidden;
  z-index: 1000;
}

.user-avatar:hover .user-dropdown {
  opacity: 1;
  visibility: visible;
  transform: translateY(0);
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  background: transparent;
  border: none;
  color: #2d3748;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 14px;
  font-weight: 500;
}

.dropdown-item:hover {
  background: rgba(72, 187, 120, 0.2);
}

.dropdown-item.logout:hover {
  background: rgba(239, 68, 68, 0.2);
  color: #e53e3e;
}

.dropdown-icon {
  font-size: 16px;
}

/* 响应式设计 */
@media (max-width: 968px) {
  .user-control-area-top-right {
    top: 15px;
    right: 15px;
  }
}

@media (max-width: 768px) {
  .main-content {
    margin-bottom: 0;
    margin-top: 100px; /* 为顶部导航留出空间 */
  }

  .user-control-area-top-right {
    top: 10px;
    right: 10px;
  }

  .user-dropdown {
    min-width: 140px;
  }

  .dropdown-item {
    padding: 10px 14px;
    font-size: 12px;
    gap: 8px;
  }
  
  .welcome-title {
    font-size: 2rem;
  }
  
  .feature-grid {
    grid-template-columns: 1fr;
    max-width: 400px;
  }
  
  .content-body {
    padding: 20px 16px;
    padding-top: 100px; /* 为顶部导航留出空间 */
  }

  .welcome-section {
    min-height: calc(100vh - 120px);
    padding: 40px 16px;
  }
  
  .component-wrapper {
    padding: 16px;
    padding-top: 120px; /* 为顶部导航留出空间 */
  }
}

@media (max-width: 480px) {
  .user-control-area-top-right {
    top: 8px;
    right: 8px;
  }

  .user-avatar {
    width: 45px;
    height: 45px;
    font-size: 14px;
  }

  .user-dropdown {
    min-width: 120px;
  }

  .dropdown-item {
    padding: 8px 12px;
    font-size: 11px;
    gap: 6px;
  }
  
  .welcome-title {
    font-size: 1.5rem;
  }
  
  .page-title {
    font-size: 20px;
  }

  .content-body {
    padding: 16px 12px;
    padding-top: 100px; /* 为顶部导航留出空间 */
  }

  .welcome-section {
    min-height: calc(100vh - 120px);
    padding: 30px 12px;
  }
  
  .component-wrapper {
    padding: 12px;
    padding-top: 120px; /* 为顶部导航留出空间 */
  }
}


</style>