<template>
  <div class="analysis-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">台风数据可视化分析</h2>
      <p class="page-subtitle">基于历史数据的动态对比分析</p>
    </div>

    <!-- 统计概览卡片 -->
    <div class="stats-overview" v-if="statistics">
      <div class="stat-card">
        <div class="stat-icon">🌀</div>
        <div class="stat-info">
          <span class="stat-value">{{ statistics.summary.total_typhoons }}</span>
          <span class="stat-label">台风总数</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📊</div>
        <div class="stat-info">
          <span class="stat-value">{{ statistics.summary.total_records }}</span>
          <span class="stat-label">数据记录</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">💨</div>
        <div class="stat-info">
          <span class="stat-value">{{ statistics.summary.max_wind }} kt</span>
          <span class="stat-label">最大风速</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🌡️</div>
        <div class="stat-info">
          <span class="stat-value">{{ statistics.summary.min_pressure }} hPa</span>
          <span class="stat-label">最低气压</span>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="charts-grid">
      <!-- 年度台风统计 -->
      <div class="chart-card">
        <div class="chart-header">
          <h3>年度台风数量统计</h3>
        </div>
        <div class="chart-body" ref="yearlyChartRef"></div>
      </div>

      <!-- 强度分布 -->
      <div class="chart-card">
        <div class="chart-header">
          <h3>台风强度分布</h3>
        </div>
        <div class="chart-body" ref="intensityChartRef"></div>
      </div>
    </div>

    <!-- 台风路径对比 -->
    <div class="compare-section">
      <div class="section-header">
        <h3>台风路径对比分析</h3>
        <div class="typhoon-selector">
          <select
            v-model="selectedTyphoons"
            multiple
            class="multi-select"
            @change="handleCompare"
          >
            <option
              v-for="t in typhoonList"
              :key="t.id"
              :value="t.id"
            >{{ t.name }} ({{ t.id }})</option>
          </select>
          <span class="select-hint">按住Ctrl多选，最多5个</span>
        </div>
      </div>

      <div class="compare-charts">
        <!-- 路径地图 -->
        <div class="chart-card large">
          <div class="chart-header">
            <h3>台风路径轨迹</h3>
          </div>
          <div class="chart-body map-body" ref="trackMapRef"></div>
        </div>

        <!-- 风速对比 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3>风速变化对比</h3>
          </div>
          <div class="chart-body" ref="windCompareRef"></div>
        </div>

        <!-- 气压对比 -->
        <div class="chart-card">
          <div class="chart-header">
            <h3>气压变化对比</h3>
          </div>
          <div class="chart-body" ref="pressureCompareRef"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue';
import http from '@/utils/http';
import * as echarts from 'echarts';

// 数据
const statistics = ref(null);
const typhoonList = ref([]);
const selectedTyphoons = ref([]);
const compareData = ref([]);

// 图表引用
const yearlyChartRef = ref(null);
const intensityChartRef = ref(null);
const trackMapRef = ref(null);
const windCompareRef = ref(null);
const pressureCompareRef = ref(null);

// 图表实例
let yearlyChart = null;
let intensityChart = null;
let trackMapChart = null;
let windCompareChart = null;
let pressureCompareChart = null;

// 颜色配置
const colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de'];

// 获取统计数据
const fetchStatistics = async () => {
  try {
    const response = await http.get('/api/prediction/statistics/');
    if (response.data.code === 200) {
      statistics.value = response.data.data;
      await nextTick();
      renderYearlyChart();
      renderIntensityChart();
    }
  } catch (error) {
    console.error('获取统计数据失败:', error);
  }
};

// 获取台风列表
const fetchTyphoonList = async () => {
  try {
    const response = await http.get('/api/prediction/typhoons/');
    if (response.data.code === 200) {
      typhoonList.value = response.data.data;
    }
  } catch (error) {
    console.error('获取台风列表失败:', error);
  }
};

// 渲染年度统计图表
const renderYearlyChart = () => {
  if (!yearlyChartRef.value || !statistics.value) return;
  
  if (yearlyChart) yearlyChart.dispose();
  yearlyChart = echarts.init(yearlyChartRef.value);
  
  const data = statistics.value.yearly;
  
  const option = {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(d => d.year),
      axisLabel: { rotate: 45 }
    },
    yAxis: { type: 'value', name: '台风数量' },
    series: [{
      type: 'bar',
      data: data.map(d => d.count),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#48bb78' },
          { offset: 1, color: '#38a169' }
        ])
      }
    }]
  };
  
  yearlyChart.setOption(option);
};

// 渲染强度分布图表
const renderIntensityChart = () => {
  if (!intensityChartRef.value || !statistics.value) return;
  
  if (intensityChart) intensityChart.dispose();
  intensityChart = echarts.init(intensityChartRef.value);
  
  const data = statistics.value.intensity;
  
  const option = {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', left: 'left' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, formatter: '{b}: {c}' },
      data: data
    }]
  };
  
  intensityChart.setOption(option);
};

// 处理台风对比
const handleCompare = async () => {
  // 限制最多5个
  if (selectedTyphoons.value.length > 5) {
    selectedTyphoons.value = selectedTyphoons.value.slice(0, 5);
  }
  
  if (selectedTyphoons.value.length === 0) {
    clearCompareCharts();
    return;
  }
  
  try {
    const response = await http.post('/api/prediction/typhoons/compare/', {
      typhoon_ids: selectedTyphoons.value
    });
    
    if (response.data.code === 200) {
      compareData.value = response.data.data;
      await nextTick();
      renderTrackMap();
      renderWindCompare();
      renderPressureCompare();
    }
  } catch (error) {
    console.error('获取对比数据失败:', error);
  }
};

// 清空对比图表
const clearCompareCharts = () => {
  if (trackMapChart) trackMapChart.clear();
  if (windCompareChart) windCompareChart.clear();
  if (pressureCompareChart) pressureCompareChart.clear();
};

// 渲染路径地图
const renderTrackMap = () => {
  if (!trackMapRef.value || compareData.value.length === 0) return;
  
  if (trackMapChart) trackMapChart.dispose();
  trackMapChart = echarts.init(trackMapRef.value);
  
  const series = compareData.value.map((typhoon, index) => ({
    name: typhoon.typhoon_name,
    type: 'lines',
    coordinateSystem: 'cartesian2d',
    data: [{
      coords: typhoon.coords
    }],
    lineStyle: {
      color: colors[index % colors.length],
      width: 2,
      opacity: 0.8
    },
    effect: {
      show: true,
      period: 6,
      trailLength: 0.2,
      symbol: 'circle',
      symbolSize: 6
    }
  }));

  // 添加散点标记起点和终点
  const scatterSeries = compareData.value.map((typhoon, index) => ({
    name: typhoon.typhoon_name + ' 轨迹点',
    type: 'scatter',
    data: typhoon.coords,
    symbolSize: 6,
    itemStyle: { color: colors[index % colors.length] }
  }));
  
  // 计算坐标范围
  let minLon = 180, maxLon = -180, minLat = 90, maxLat = -90;
  compareData.value.forEach(t => {
    t.coords.forEach(([lon, lat]) => {
      minLon = Math.min(minLon, lon);
      maxLon = Math.max(maxLon, lon);
      minLat = Math.min(minLat, lat);
      maxLat = Math.max(maxLat, lat);
    });
  });
  
  const option = {
    tooltip: { trigger: 'item' },
    legend: {
      data: compareData.value.map(t => t.typhoon_name),
      top: 10
    },
    grid: { left: '5%', right: '5%', top: '15%', bottom: '10%' },
    xAxis: {
      type: 'value',
      name: '经度',
      min: Math.floor(minLon - 5),
      max: Math.ceil(maxLon + 5),
      axisLabel: { formatter: '{value}°E' }
    },
    yAxis: {
      type: 'value',
      name: '纬度',
      min: Math.floor(minLat - 5),
      max: Math.ceil(maxLat + 5),
      axisLabel: { formatter: '{value}°N' }
    },
    series: [...series, ...scatterSeries]
  };
  
  trackMapChart.setOption(option);
};

// 渲染风速对比
const renderWindCompare = () => {
  if (!windCompareRef.value || compareData.value.length === 0) return;
  
  if (windCompareChart) windCompareChart.dispose();
  windCompareChart = echarts.init(windCompareRef.value);
  
  const maxLen = Math.max(...compareData.value.map(t => t.wind.length));
  const xData = Array.from({ length: maxLen }, (_, i) => i + 1);
  
  const series = compareData.value.map((typhoon, index) => ({
    name: typhoon.typhoon_name,
    type: 'line',
    data: typhoon.wind,
    smooth: true,
    lineStyle: { color: colors[index % colors.length] },
    itemStyle: { color: colors[index % colors.length] }
  }));
  
  const option = {
    tooltip: { trigger: 'axis' },
    legend: { data: compareData.value.map(t => t.typhoon_name), top: 5 },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: xData, name: '时间点' },
    yAxis: { type: 'value', name: '风速 (kt)' },
    series
  };
  
  windCompareChart.setOption(option);
};

// 渲染气压对比
const renderPressureCompare = () => {
  if (!pressureCompareRef.value || compareData.value.length === 0) return;
  
  if (pressureCompareChart) pressureCompareChart.dispose();
  pressureCompareChart = echarts.init(pressureCompareRef.value);
  
  // 处理气压数据，将null/undefined转换为null（ECharts会跳过这些点）
  const processedData = compareData.value.map((typhoon, idx) => {
    const pressureArray = typhoon.pressure || [];
    // 将null/undefined转换为null，保留数字值
    const processed = pressureArray.map(val => {
      if (val === null || val === undefined || val === '') {
        return null;
      }
      const numVal = Number(val);
      return isNaN(numVal) ? null : numVal;
    });
    
    // 检查是否有有效数据
    const validCount = processed.filter(v => v !== null).length;
    console.log(`台风 ${typhoon.typhoon_name}: 总数据点 ${processed.length}, 有效数据点 ${validCount}`);
    
    return {
      data: processed,
      name: typhoon.typhoon_name,
      hasValidData: validCount > 0
    };
  });
  
  // 过滤掉完全没有有效数据的台风
  const validSeries = processedData.filter(item => item.hasValidData);
  
  if (validSeries.length === 0) {
    // 如果所有台风都没有有效数据，显示提示
    pressureCompareChart.setOption({
      title: {
        text: '暂无气压数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      }
    });
    return;
  }
  
  // 计算最大长度
  const maxLen = Math.max(...validSeries.map(item => item.data.length), 0);
  const xData = Array.from({ length: maxLen }, (_, i) => i + 1);
  
  // 创建系列数据，只包含有有效数据的台风
  const series = validSeries.map((item, index) => {
    // 找到原始索引以获取正确的颜色
    const originalIndex = compareData.value.findIndex(t => t.typhoon_name === item.name);
    const colorIndex = originalIndex >= 0 ? originalIndex : index;
    
    return {
      name: item.name,
      type: 'line',
      data: item.data,
      smooth: true,
      lineStyle: { color: colors[colorIndex % colors.length] },
      itemStyle: { color: colors[colorIndex % colors.length] },
      symbol: 'circle',
      symbolSize: 4,
      connectNulls: false // 不连接null值，这样null值会被跳过
    };
  });
  
  const option = {
    tooltip: { 
      trigger: 'axis',
      formatter: function(params) {
        let result = params[0].name + '<br/>';
        params.forEach(param => {
          if (param.value !== null && param.value !== undefined && !isNaN(param.value)) {
            result += param.marker + param.seriesName + ': ' + param.value + ' hPa<br/>';
          }
        });
        return result;
      }
    },
    legend: { 
      data: validSeries.map(item => item.name), 
      top: 5 
    },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: xData, name: '时' },
    yAxis: { type: 'value', name: '压 (hPa)', inverse: true },
    series
  };
  
  pressureCompareChart.setOption(option);
  
  // 如果有台风被过滤掉了，在控制台提示
  if (validSeries.length < processedData.length) {
    const filteredNames = processedData
      .filter(item => !item.hasValidData)
      .map(item => item.name);
    console.warn('以下台风没有有效气压数据，已从图表中排除:', filteredNames);
  }
};

// 窗口大小变化时重绘图表
const handleResize = () => {
  yearlyChart?.resize();
  intensityChart?.resize();
  trackMapChart?.resize();
  windCompareChart?.resize();
  pressureCompareChart?.resize();
};

onMounted(() => {
  fetchStatistics();
  fetchTyphoonList();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  yearlyChart?.dispose();
  intensityChart?.dispose();
  trackMapChart?.dispose();
  windCompareChart?.dispose();
  pressureCompareChart?.dispose();
});
</script>

<style scoped>
.analysis-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
  min-height: 100%;
  overflow-y: auto;
}

.page-header {
  text-align: center;
  margin-bottom: 24px;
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

/* 统计概览 */
.stats-overview {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-4px);
}

.stat-icon {
  font-size: 36px;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #2d3748;
}

.stat-label {
  font-size: 14px;
  color: #718096;
}

/* 图表网格 */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.chart-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-card.large {
  grid-column: span 2;
}

.chart-header {
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e2e8f0;
}

.chart-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.chart-body {
  height: 300px;
}

.map-body {
  height: 400px;
}

/* 对比区域 */
.compare-section {
  margin-top: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  font-size: 20px;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.compare-charts {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.typhoon-selector {
  display: flex;
  align-items: center;
  gap: 12px;
}

.multi-select {
  width: 300px;
  height: 100px;
  padding: 8px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  background: white;
}

.multi-select:focus {
  outline: none;
  border-color: #48bb78;
  box-shadow: 0 0 0 3px rgba(72, 187, 120, 0.2);
}

.select-hint {
  font-size: 12px;
  color: #718096;
}

/* 响应式 */
@media (max-width: 1024px) {
  .stats-overview {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .charts-grid,
  .compare-charts {
    grid-template-columns: 1fr;
  }
  
  .chart-card.large {
    grid-column: span 1;
  }
}

@media (max-width: 768px) {
  .analysis-container {
    padding: 16px;
  }
  
  .stats-overview {
    grid-template-columns: 1fr;
  }
  
  .section-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .typhoon-selector {
    width: 100%;
  }
  
  .typhoon-selector .el-select {
    width: 100% !important;
  }
}
</style>
