<template>
  <div class="iframe-container">
    <iframe :src="predictServiceUrl" class="iframe" frameborder="0"></iframe>
  </div>
</template>

<script setup>
// 预测服务地址（可通过环境变量 VITE_PREDICT_SERVICE_URL 覆盖）
const predictServiceUrl = import.meta.env.VITE_PREDICT_SERVICE_URL || 'http://127.0.0.1:8511/';
</script>

<style scoped>

.iframe-container {
  width: 100%;
  /* 100vh - 导航栏(80px) - 组件头部padding(40px) - 组件内容padding(40px) */
  height: calc(100vh - 160px);
  display: flex;
  flex-direction: column;
  position: relative;
  min-height: 500px; /* 设置最小高度 */
  overflow: hidden; /* 防止内容溢出 */
}

.iframe {
  width: 100%;
  height: 100%;
  border: none;
  flex: 1;
  background: white;
  border-radius: 8px; /* 添加圆角 */
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1); /* 添加阴影 */
}

/* 响应式设计 */
@media (max-width: 768px) {
  .iframe-container {
    /* 移动端调整padding */
    height: calc(100vh - 120px);
    min-height: 400px;
  }
}

@media (max-width: 480px) {
  .iframe-container {
    height: calc(100vh - 100px);
    min-height: 350px;
  }
  
  .iframe {
    border-radius: 4px;
  }
}

</style>
