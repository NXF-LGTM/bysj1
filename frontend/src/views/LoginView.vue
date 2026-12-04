<template>
  <div class="login-container">
    <div class="login-content">
      <div class="logo-section">
        <img src="@/assets/logo.svg" alt="logo" class="logo" />
      </div>

      <div class="form-container">
        <div class="welcome-section">
          <h1 class="welcome-title">欢迎！</h1>
          <h2 class="signin-title">{{ isLogin ? '登录到' : '注册到' }}</h2>
          <p class="form-description">{{ isLogin ? '访问您的账户' : '创建您的账户' }}</p>
        </div>

        <form @submit.prevent="isLogin ? handleLogin() : handleRegister()" class="login-form">
          <div class="input-wrapper">
            <label class="input-label">用户名</label>
            <input v-model="username" type="text" placeholder="请输入用户名" required class="form-input" />
          </div>

          <div class="input-wrapper" v-if="!isLogin">
            <label class="input-label">邮箱</label>
            <input v-model="email" type="email" placeholder="请输入邮箱" required class="form-input" />
          </div>

          <div class="input-wrapper" v-if="!isLogin">
            <label class="input-label">手机号</label>
            <input v-model="phone" type="text" placeholder="请输入手机号" required class="form-input" />
          </div>

          <div class="input-wrapper">
            <label class="input-label">密码</label>
            <div class="password-input">
              <input v-model="password" :type="showPassword ? 'text' : 'password'" placeholder="请输入密码" required class="form-input" />
              <div class="password-icon" @click="showPassword = !showPassword" title="显示/隐藏密码">
                <!-- 睁眼图标 -->
                <svg v-if="showPassword" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                  <circle cx="12" cy="12" r="3" />
                </svg>
                <!-- 闭眼图标（带斜线） -->
                <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94" />
                  <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19" />
                  <path d="m14.12 14.12a3 3 0 1 1-4.24-4.24" />
                  <line x1="1" y1="1" x2="23" y2="23" />
                </svg>
              </div>
            </div>
          </div>

          <div class="role-selection" v-if="!isLogin">
            <label class="input-label">角色</label>
            <div class="role-buttons">
              <button type="button" v-for="role in roles" :key="role.role"
                :class="['role-btn', { 'active': selectedRole === role.role }]" @click="selectedRole = role.role">
                {{ role.display }}
              </button>
            </div>
          </div>

          <div class="form-options" v-if="isLogin">
            <label class="remember-checkbox">
              <input type="checkbox" v-model="rememberMe" />
              <span class="checkmark"></span>
              记住我
            </label>
            <a href="#" class="forgot-link">忘记密码？</a>
          </div>

          <div class="alert error" v-if="errorMessage">{{ errorMessage }}</div>
          <div class="alert success" v-if="successMessage">{{ successMessage }}</div>

          <button type="submit" class="submit-btn">
            {{ isLogin ? '登录' : '注册' }}
          </button>

          <div class="form-footer">
            <span class="footer-text">{{ isLogin ? "没有账户？" : "已有账户？" }}</span>
            <a href="#" @click.prevent="toggleForm" class="footer-link">{{ isLogin ? '注册' : '登录' }}</a>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/stores/userStore";
import http from "@/utils/http";
const username = ref("");
const password = ref("");
const showPassword = ref(false);
const email = ref("");
const phone = ref("");
const rememberMe = ref(false);
const isLogin = ref(true);
const errorMessage = ref("");
const successMessage = ref("");
const router = useRouter();
const userStore = useUserStore();

// 角色选择
const roles = [
  { role: 'user', display: '普通用户', allow: ['analysis', 'predict_result', 'model_evaluation'] },
  { role: 'admin', display: '管理员', allow: ['analysis', 'predict_result', 'model_evaluation', 'users', 'dataset'] }
];
const selectedRole = ref('user'); // 默认选择普通用户

// 页面加载时检查本地存储
onMounted(() => {
  // 检查是否已登录
  const sessionId = localStorage.getItem("sessionId");
  if (sessionId) {
    router.push("/home");
    return;
  }
  const savedCredentials = localStorage.getItem("userCredentials");
  if (savedCredentials) {
    const credentials = JSON.parse(savedCredentials);
    username.value = credentials.username;
    password.value = credentials.password;
    rememberMe.value = true;
  }
});

// 切换登录/注册表单
function toggleForm() {
  isLogin.value = !isLogin.value;
  errorMessage.value = "";
  successMessage.value = "";
}

// 处理注册
async function handleRegister() {
  errorMessage.value = "";
  successMessage.value = "";
  try {
    const response = await http.post('/api/users/', {
      username: username.value,
      email: email.value,
      password: password.value,
      phone: phone.value,
      role: selectedRole.value
    });
    const data = response.data;
    if (data.code === 200) {
      successMessage.value = data.message || "注册成功，请登录";
      // 3秒后切换到登录表单
      setTimeout(() => {
        isLogin.value = true;
        successMessage.value = "";
      }, 3000);
    } else {
      errorMessage.value = data.message || "注册失败";
    }
  } catch (error) {
    errorMessage.value = error.response?.data?.message || error.message || '注册过程中发生错误';
  }
}

// 处理登录
async function handleLogin() {
  console.log(username.value, password.value);
  errorMessage.value = "";
  successMessage.value = "";
  try {
    const response = await http.post('/api/users/login/', {
      username: username.value,
      password: password.value
    });
    const data = response.data;
    if (data.code === 200) {
      // 获取用户信息
      const userData = data.data;

      // 根据角色获取权限
      const roleConfig = roles.find(role => role.role === userData.role);
      const userPermissions = roleConfig ? roleConfig.allow : [];

      // 保存用户信息到localStorage
      localStorage.setItem("userId", userData.user_id);
      localStorage.setItem("username", userData.username);
      localStorage.setItem("userRole", userData.role);
      localStorage.setItem("userPermissions", JSON.stringify(userPermissions));

      // 生成一个会话标识，用于判断用户是否登录
      const sessionId = Date.now().toString();
      localStorage.setItem("sessionId", sessionId);

      // 保存用户信息到store
      userStore.setUsername(userData.username);
      userStore.setUserId(userData.user_id);
      userStore.setUserRole(userData.role);
      userStore.setUserPermissions(userPermissions);

      // 处理"记住我"逻辑
      if (rememberMe.value) {
        // 保存凭据到本地存储
        const credentials = {
          username: username.value,
          password: password.value
        };
        localStorage.setItem("userCredentials", JSON.stringify(credentials));
      } else {
        // 如果未选中"记住我"，清除本地存储
        localStorage.removeItem("userCredentials");
      }

      // 根据角色导航到不同页面
      if (userData.role === 'admin') {
        // 管理员直接进入后台管理
        router.push("/admin");
      } else {
        // 普通用户进入首页
        router.push("/home");
      }
    } else {
      errorMessage.value = data.message || "登录失败";
    }
  } catch (error) {
    errorMessage.value = error.response?.data?.message || error.message || '登录过程中发生错误';
  }
}
</script>

<style scoped>
.login-container {
  width: 100%;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: url('/login-bg.jpg') no-repeat center center;
  background-size: cover;
  position: relative;
}

.login-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
  z-index: 1;
}

/* 登录内容区域 */
.login-content {
  position: relative;
  z-index: 2;
  padding: 40px 60px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
  max-width: 500px;
  width: 100%;
  margin: 20px;
}

.logo-section {
  margin-bottom: 60px;
}

.logo {
  width: 80px;
  height: auto;
}

.form-container {
  width: 100%;
  max-width: 400px;
}

.welcome-section {
  margin-bottom: 40px;
}

.welcome-title {
  font-size: 2.2rem;
  font-weight: 400;
  color: #333;
  margin: 0 0 16px 0;
  line-height: 1.2;
}

.signin-title {
  font-size: 1.8rem;
  font-weight: 500;
  color: #3a1010;
  margin: 0 0 8px 0;
  line-height: 1.2;
}

.form-description {
  color: #666;
  font-size: 0.9rem;
  margin: 0;
  line-height: 1.4;
}

.login-form {
  width: 100%;
}

.input-wrapper {
  margin-bottom: 24px;
}

.input-label {
  display: block;
  font-size: 0.9rem;
  color: #333;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-input {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #e1e5e9;
  border-radius: 6px;
  font-size: 0.95rem;
  color: #333;
  background: #fff;
  transition: all 0.2s ease;
  box-sizing: border-box;
}

.form-input:focus {
  outline: none;
  border-color: #000;
  box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.1);
}

.form-input::placeholder {
  color: #999;
  font-size: 0.9rem;
}

.password-input {
  position: relative;
}

.password-icon {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  color: #666;
  cursor: pointer;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
}

.remember-checkbox {
  display: flex;
  align-items: center;
  font-size: 0.9rem;
  color: #666;
  cursor: pointer;
  position: relative;
}

.remember-checkbox input[type="checkbox"] {
  margin-right: 8px;
  width: 16px;
  height: 16px;
  opacity: 0;
  position: absolute;
}

.checkmark {
  width: 16px;
  height: 16px;
  border: 1px solid #ddd;
  border-radius: 3px;
  margin-right: 8px;
  position: relative;
  background: #fff;
}

.remember-checkbox input[type="checkbox"]:checked + .checkmark {
  background: #000;
  border-color: #000;
}

.remember-checkbox input[type="checkbox"]:checked + .checkmark::after {
  content: '✓';
  position: absolute;
  left: 3px;
  top: -1px;
  color: #fff;
  font-size: 12px;
  font-weight: bold;
}

.forgot-link {
  font-size: 0.9rem;
  color: #666;
  text-decoration: none;
}

.forgot-link:hover {
  color: #000;
}

.submit-btn {
  width: 100%;
  padding: 16px;
  background: #000;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: 24px;
}

.submit-btn:hover {
  background: #333;
  transform: translateY(-1px);
}

.submit-btn:active {
  transform: translateY(0);
}

.alert {
  width: 100%;
  padding: 12px 16px;
  border-radius: 6px;
  margin-bottom: 20px;
  font-size: 0.9rem;
  text-align: center;
}

.error {
  background: #fee;
  color: #c33;
  border: 1px solid #fcc;
}

.success {
  background: #efe;
  color: #363;
  border: 1px solid #cfc;
}

.form-footer {
  text-align: center;
  font-size: 0.9rem;
}

.footer-text {
  color: #666;
}

.footer-link {
  color: #000;
  text-decoration: none;
  font-weight: 500;
  margin-left: 4px;
}

.footer-link:hover {
  text-decoration: underline;
}

/* 角色选择样式 */
.role-selection {
  margin-bottom: 24px;
}

.role-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(80px, 1fr));
  gap: 8px;
  margin-top: 8px;
}

.role-btn {
  padding: 10px 12px;
  background: #f8f9fa;
  border: 1px solid #e1e5e9;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;
}

.role-btn:hover {
  background: #e9ecef;
  border-color: #adb5bd;
}

.role-btn.active {
  background: #000;
  color: white;
  border-color: #000;
}



/* 响应式设计 */
@media (max-width: 1024px) {
  .login-content {
    padding: 40px 40px;
    max-width: 450px;
  }
}

@media (max-width: 768px) {
  .login-content {
    padding: 30px 25px;
    max-width: 400px;
    margin: 15px;
  }
  
  .form-container {
    max-width: none;
  }
  
  .role-buttons {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .login-content {
    padding: 25px 20px;
    margin: 10px;
  }
  
  .welcome-title {
    font-size: 1.8rem;
  }
  
  .signin-title {
    font-size: 1.5rem;
  }
  
  .role-buttons {
    grid-template-columns: 1fr;
  }
}

</style>