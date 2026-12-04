import axios from 'axios';
import { useUserStore } from '@/stores/userStore';

// Create axios instance（使用相对路径，通过 Vite 代理转发到后端，避免跨域问题）
const http = axios.create({
  baseURL: "",  // 留空，走 Vite proxy（/api → http://127.0.0.1:12340）
  timeout: 30000,  // 30s，LSTM 模型首次加载需要较长时间
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
});

// Request interceptor to add sessionId to requests
http.interceptors.request.use(
  (config) => {
    // 添加调试日志
    console.log('🔄 发送请求:', {
      url: config.url,
      method: config.method,
      baseURL: config.baseURL,
      headers: config.headers,
      data: config.data
    });
    
    // 从localStorage获取sessionId
    const sessionId = localStorage.getItem('sessionId');
    if (sessionId) {
      config.headers['X-Session-ID'] = sessionId;
    }
    
    // 如果是FormData，移除Content-Type让浏览器自动设置
    if (config.data instanceof FormData) {
      delete config.headers['Content-Type'];
    }
    
    return config;
  },
  (error) => {
    console.error('❌ 请求拦截器错误:', error);
    return Promise.reject(error);
  }
);

// Response interceptor to handle session expiration
http.interceptors.response.use(
  (response) => {
    // 添加响应成功日志
    console.log('✅ 请求成功:', {
      url: response.config.url,
      status: response.status,
      data: response.data
    });
    return response;
  },
  (error) => {
    // 添加详细的错误日志
    console.error('❌ 请求失败:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      statusText: error.response?.statusText,
      headers: error.response?.headers,
      data: error.response?.data,
      message: error.message
    });
    
    // 如果是401未授权错误，可能是会话过期
    if (error.response && error.response.status === 401) {
      const userStore = useUserStore();
      userStore.logout();
      // 重定向到登录页（使用 import.meta.env.BASE_URL 兼容子路径部署）
      const base = import.meta.env.BASE_URL || '/';
      window.location.href = base + 'login';
    }
    
    // 如果是403错误，提供更详细的调试信息
    if (error.response && error.response.status === 403) {
      console.error('🚫 403 Forbidden 错误详情:', {
        '可能原因': [
          '1. CORS预检请求被拒绝',
          '2. 请求头缺失或不正确',
          '3. 服务器权限配置问题'
        ],
        '请求详情': {
          url: error.config?.url,
          method: error.config?.method,
          headers: error.config?.headers,
          data: error.config?.data
        },
        '响应详情': {
          status: error.response?.status,
          statusText: error.response?.statusText,
          headers: error.response?.headers,
          data: error.response?.data
        }
      });
    }
    
    return Promise.reject(error);
  }
);

export default http; 