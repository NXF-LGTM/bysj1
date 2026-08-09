<template>
  <div class="model-evaluation-container">
    <div class="page-header">
      <h2 class="page-title">模型评估</h2>
      <p class="page-subtitle">LSTM台风预测模型性能评估</p>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>加载评估数据中...</p>
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="error-state">
      <div class="error-icon">⚠️</div>
      <p class="error-message">{{ error }}</p>
      <p class="error-hint">请先运行评估命令: python manage.py evaluate_model</p>
    </div>

    <!-- 评估数据展示 -->
    <div v-else-if="evaluationData" class="evaluation-content">
      <!-- 评估指标卡片 -->
      <div class="metrics-grid">
        <!-- 路径误差卡片 -->
        <div class="metric-card path-card">
          <div class="card-header">
            <span class="card-icon">🎯</span>
            <h3>路径预测误差</h3>
          </div>
          <div class="card-body">
            <div class="metric-item primary">
              <span class="metric-label">平均误差</span>
              <span class="metric-value">{{ evaluationData.metrics.path.mean_error.toFixed(2) }}°</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">标准差</span>
              <span class="metric-value">{{ evaluationData.metrics.path.std_error.toFixed(2) }}°</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">最大误差</span>
              <span class="metric-value">{{ evaluationData.metrics.path.max_error.toFixed(2) }}°</span>
            </div>
          </div>
        </div>

        <!-- 纬度预测卡片 -->
        <div class="metric-card" v-if="evaluationData.metrics.lat">
          <div class="card-header">
            <span class="card-icon">📍</span>
            <h3>纬度预测</h3>
          </div>
          <div class="card-body">
            <div class="metric-item">
              <span class="metric-label">MAE</span>
              <span class="metric-value">{{ evaluationData.metrics.lat.mae.toFixed(4) }}°</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">RMSE</span>
              <span class="metric-value">{{ evaluationData.metrics.lat.rmse.toFixed(4) }}°</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">R²</span>
              <span class="metric-value" :class="getR2Class(evaluationData.metrics.lat.r2)">
                {{ evaluationData.metrics.lat.r2.toFixed(4) }}
              </span>
            </div>
          </div>
        </div>

        <!-- 经度预测卡片 -->
        <div class="metric-card" v-if="evaluationData.metrics.lon">
          <div class="card-header">
            <span class="card-icon">🌐</span>
            <h3>经度预测</h3>
          </div>
          <div class="card-body">
            <div class="metric-item">
              <span class="metric-label">MAE</span>
              <span class="metric-value">{{ evaluationData.metrics.lon.mae.toFixed(4) }}°</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">RMSE</span>
              <span class="metric-value">{{ evaluationData.metrics.lon.rmse.toFixed(4) }}°</span>
            </div>
            <div class="metric-item">
              <span class="metric-label">R²</span>
              <span class="metric-value" :class="getR2Class(evaluationData.metrics.lon.r2)">
                {{ evaluationData.metrics.lon.r2.toFixed(4) }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 图表展示 -->
      <div class="charts-section">
        <!-- 误差分布图 -->
        <div class="chart-card" v-if="evaluationData.charts.error_distribution">
          <div class="chart-header">
            <h3>误差分布图</h3>
            <p class="chart-description">各维度预测误差的分布情况</p>
          </div>
          <div class="chart-body">
            <img :src="getImageUrl(evaluationData.charts.error_distribution)" alt="误差分布图" class="chart-image" />
          </div>
        </div>

        <!-- 预测vs实际对比图 -->
        <div class="chart-card" v-if="evaluationData.charts.prediction_vs_actual">
          <div class="chart-header">
            <h3>预测值 vs 实际值</h3>
            <p class="chart-description">预测值与实际值的散点对比，红色虚线为理想预测</p>
          </div>
          <div class="chart-body">
            <img :src="getImageUrl(evaluationData.charts.prediction_vs_actual)" alt="预测vs实际对比图" class="chart-image" />
          </div>
        </div>
      </div>

      <!-- 评估说明 -->
      <div class="evaluation-notes">
        <h3>评估指标说明</h3>
        <ul>
          <li><strong>MAE (平均绝对误差)</strong>: 预测值与实际值之间差异的平均值，越小越好</li>
          <li><strong>RMSE (均方根误差)</strong>: 预测误差的标准差，对大误差更敏感，越小越好</li>
          <li><strong>R² (决定系数)</strong>: 模型拟合优度，范围0-1，越接近1表示模型越好（负值表示模型表现差于平均值）</li>
          <li><strong>路径误差</strong>: 预测位置与实际位置之间的欧氏距离（经纬度）</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import http from '@/utils/http';

const loading = ref(true);
const error = ref(null);
const evaluationData = ref(null);

// 获取评估数据
const fetchEvaluationData = async () => {
  try {
    loading.value = true;
    error.value = null;
    
    const response = await http.get('/api/prediction/evaluation/');
    
    if (response.data.code === 200) {
      evaluationData.value = response.data.data;
    } else {
      error.value = response.data.error || '获取评估数据失败';
    }
  } catch (err) {
    console.error('获取评估数据失败:', err);
    if (err.response?.status === 404) {
      error.value = '评估数据不存在';
    } else {
      error.value = '网络错误，请稍后重试';
    }
  } finally {
    loading.value = false;
  }
};

// 获取图片URL
const getImageUrl = (path) => {
  return path;  // 使用相对路径，由 http.js 的 baseURL 自动拼接
};

// 根据R²值返回样式类
const getR2Class = (r2) => {
  if (r2 >= 0.8) return 'excellent';
  if (r2 >= 0.6) return 'good';
  if (r2 >= 0.4) return 'fair';
  return 'poor';
};

onMounted(() => {
  fetchEvaluationData();
});
</script>

<style scoped>
.model-evaluation-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 16px;
  color: #718096;
}

/* 加载和错误状态 */
.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(72, 187, 120, 0.2);
  border-top-color: #48bb78;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.error-message {
  font-size: 18px;
  color: #e53e3e;
  margin-bottom: 8px;
}

.error-hint {
  font-size: 14px;
  color: #718096;
  font-family: monospace;
  background: rgba(0, 0, 0, 0.05);
  padding: 8px 16px;
  border-radius: 4px;
}

/* 评估内容 */
.evaluation-content {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

/* 指标网格 */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
}

.metric-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.metric-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(72, 187, 120, 0.2);
}

.metric-card.path-card {
  border-left: 4px solid #48bb78;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e2e8f0;
}

.card-icon {
  font-size: 24px;
}

.card-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.card-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.metric-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f7fafc;
  border-radius: 6px;
}

.metric-item.primary {
  background: linear-gradient(135deg, #48bb78, #68d391);
  color: white;
}

.metric-item.primary .metric-label,
.metric-item.primary .metric-value {
  color: white;
  font-weight: 600;
}

.metric-label {
  font-size: 14px;
  color: #718096;
  font-weight: 500;
}

.metric-value {
  font-size: 16px;
  font-weight: 700;
  color: #2d3748;
}

.metric-value.excellent {
  color: #38a169;
}

.metric-value.good {
  color: #48bb78;
}

.metric-value.fair {
  color: #ed8936;
}

.metric-value.poor {
  color: #e53e3e;
}

/* 图表区域 */
.charts-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.chart-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-header {
  margin-bottom: 20px;
}

.chart-header h3 {
  font-size: 20px;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 8px;
}

.chart-description {
  font-size: 14px;
  color: #718096;
  margin: 0;
}

.chart-body {
  display: flex;
  justify-content: center;
  align-items: center;
}

.chart-image {
  max-width: 100%;
  height: auto;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 评估说明 */
.evaluation-notes {
  background: linear-gradient(135deg, rgba(230, 243, 255, 0.8), rgba(212, 240, 247, 0.6));
  border-left: 4px solid #48bb78;
  border-radius: 8px;
  padding: 20px 24px;
}

.evaluation-notes h3 {
  font-size: 18px;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 16px;
}

.evaluation-notes ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.evaluation-notes li {
  font-size: 14px;
  color: #4a5568;
  line-height: 1.8;
  padding: 8px 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.evaluation-notes li:last-child {
  border-bottom: none;
}

.evaluation-notes strong {
  color: #2d3748;
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .model-evaluation-container {
    padding: 16px;
  }

  .page-title {
    font-size: 24px;
  }

  .metrics-grid {
    grid-template-columns: 1fr;
  }

  .chart-card {
    padding: 16px;
  }
}
</style>
