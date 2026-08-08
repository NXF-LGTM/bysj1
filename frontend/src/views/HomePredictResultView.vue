<template>
  <div class="predict-container">
    <div class="control-card">
      <h3>🌀 台风路径预测（LSTM模型）</h3>
      <div class="control-group">
        <select v-model="selectedTyphoon" class="typhoon-select" @change="onTyphoonSelect">
          <option value="">-- 请选择台风 --</option>
          <option v-for="t in typhoonList" :key="t.id" :value="t.id">
            {{ t.name }} ({{ t.id }})
          </option>
        </select>
        <button class="predict-btn" @click="doPredict" :disabled="!selectedTyphoon || loading">
          {{ loading ? 'LSTM预测中...' : '🔮 LSTM预测未来走向' }}
        </button>
        <button class="refresh-btn" @click="loadTyphoons" :disabled="loading">
          🔄 刷新列表
        </button>
      </div>
      <div v-if="typhoonList.length === 0 && !loading" class="tip-text">
        ⚠️ 暂无台风数据，请先导入台风数据
      </div>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>正在使用LSTM模型预测...</p>
    </div>

    <div v-else-if="prediction && prediction.length > 0" class="result-card">
      <!-- 路径地图（历史路径 + 预测路径） -->
      <div class="chart-card">
        <h4>📌 台风路径预测 - {{ typhoonName }}</h4>
        <div ref="mapChartRef" class="chart-map"></div>
      </div>

      <!-- 强度图表（只显示预测值） -->
      <div class="chart-row">
        <div class="chart-card">
          <h4>💨 风速变化预测（LSTM）</h4>
          <div ref="windChartRef" class="chart-small"></div>
        </div>
        <div class="chart-card">
          <h4>🌡️ 气压变化预测（LSTM）</h4>
          <div ref="pressureChartRef" class="chart-small"></div>
        </div>
      </div>

      <!-- 预测数据表格 -->
      <div class="data-card">
        <h4>📊 LSTM预测数据详情</h4>
        <div class="table-wrapper">
          <table class="data-table">
            <thead>
              <tr><th>时效(h)</th><th>纬度(°N)</th><th>经度(°E)</th><th>风速(kt)</th><th>气压(hPa)</th></tr>
            </thead>
            <tbody>
              <tr v-for="p in prediction" :key="p.hour">
                <td class="hour-cell">+{{ p.hour }}h</td>
                <td>{{ p.lat.toFixed(2) }}</td>
                <td>{{ p.lon.toFixed(2) }}</td>
                <td>{{ p.wind.toFixed(1) }}</td>
                <td>{{ p.pressure.toFixed(0) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-else-if="!loading && selectedTyphoon" class="empty-state">
      <span class="empty-icon">🌊</span>
      <p>暂无预测数据，请确保台风有足够的历史轨迹（至少5个点）</p>
    </div>

    <div v-else-if="!loading && !selectedTyphoon" class="empty-state">
      <span class="empty-icon">🌀</span>
      <p>请选择一个台风，然后点击"LSTM预测未来走向"</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const API_BASE = 'http://localhost:12340/api'

const typhoonList = ref([])
const selectedTyphoon = ref('')
const typhoonName = ref('')
const loading = ref(false)
const prediction = ref(null)
const historyPoints = ref([])  // 保存历史轨迹点用于地图显示

// 图表实例
let mapChart = null
let windChart = null
let pressureChart = null

const mapChartRef = ref(null)
const windChartRef = ref(null)
const pressureChartRef = ref(null)

// 加载台风列表
const loadTyphoons = async () => {
  try {
    loading.value = true
    const res = await axios.get(`${API_BASE}/prediction/typhoons/`)
    console.log('台风列表API返回:', res.data)
    if (res.data.code === 200) {
      typhoonList.value = res.data.data || []
      console.log(`加载了 ${typhoonList.value.length} 个台风`)
    } else {
      console.error('获取台风列表失败:', res.data)
      typhoonList.value = []
    }
  } catch (e) {
    console.error('加载台风列表失败:', e)
    typhoonList.value = []
  } finally {
    loading.value = false
  }
}

// 选择台风时的处理
const onTyphoonSelect = () => {
  prediction.value = null
  historyPoints.value = []
  // 清除图表
  if (mapChart) {
    mapChart.dispose()
    mapChart = null
  }
  if (windChart) {
    windChart.dispose()
    windChart = null
  }
  if (pressureChart) {
    pressureChart.dispose()
    pressureChart = null
  }
}

// 保存预测结果到数据库
const savePredictionToDB = async (typhoonId, typhoonNameVal, predictions) => {
  try {
    const saveData = {
      typhoon_id: typhoonId,
      typhoon_name: typhoonNameVal,
      predictions: predictions.map(p => ({
        hour: p.hour,
        lat: p.lat,
        lon: p.lon,
        wind: p.wind,
        pressure: p.pressure
      }))
    }
    const response = await axios.post(`${API_BASE}/dataset/save_prediction/`, saveData)
    if (response.data.code === 200) {
      console.log('✅ 预测结果已保存到数据库')
    } else {
      console.error('保存失败:', response.data)
    }
  } catch (e) {
    console.error('保存预测结果失败:', e)
  }
}

// 使用 LSTM 模型预测
const doPredict = async () => {
  if (!selectedTyphoon.value) {
    alert('请先选择一个台风')
    return
  }
  
  loading.value = true
  const selected = typhoonList.value.find(t => t.id === selectedTyphoon.value)
  typhoonName.value = selected?.name || selectedTyphoon.value
  
  console.log('开始LSTM预测台风:', selectedTyphoon.value, typhoonName.value)
  
  try {
    // 1. 获取历史轨迹（用于地图显示历史路径）
    const trackRes = await axios.get(`${API_BASE}/prediction/typhoons/${selectedTyphoon.value}/track/`)
    if (trackRes.data.code === 200) {
      historyPoints.value = trackRes.data.data.points || []
      console.log(`历史轨迹点数量: ${historyPoints.value.length}`)
    }
    
    // 2. 调用 LSTM 预测 API
    const url = `${API_BASE}/prediction/lstm-predict/${selectedTyphoon.value}/`
    const res = await axios.get(url)
    
    if (res.data.code !== 200) {
      alert(res.data.error || 'LSTM预测失败')
      loading.value = false
      return
    }
    
    const predictions = res.data.data.predictions
    console.log('LSTM预测结果:', predictions)
    
    // 转换数据格式
    prediction.value = predictions.map(p => ({
      hour: p.forecast_hour,
      lat: p.lat,
      lon: p.lon,
      wind: p.wind_speed,
      pressure: p.pressure
    }))
    
    // 保存预测结果到数据库
    await savePredictionToDB(selectedTyphoon.value, typhoonName.value, prediction.value)
    
    // 等待DOM更新后渲染图表
    await nextTick()
    setTimeout(() => {
      renderMapChart()
      renderWindChart()
      renderPressureChart()
    }, 100)
    
  } catch (e) {
    console.error('LSTM预测失败详情:', e)
    const errorMsg = e.response?.data?.error || e.message || '网络错误'
    if (errorMsg.includes('模型未训练')) {
      alert('LSTM模型未训练，请先运行训练脚本: python algorithm/train/script/lstm.py')
    } else {
      alert('LSTM预测失败: ' + errorMsg)
    }
  } finally {
    loading.value = false
  }
}

// 渲染路径地图（历史路径 + 预测路径）
const renderMapChart = () => {
  console.log('开始渲染地图，容器:', mapChartRef.value)
  if (!mapChartRef.value) return
  
  if (mapChart) {
    mapChart.dispose()
    mapChart = null
  }
  
  try {
    mapChart = echarts.init(mapChartRef.value)
    
    // 历史路径坐标（蓝色实线）
    const historyCoords = historyPoints.value
      .filter(p => p.lon && p.lat)
      .map(p => [p.lon, p.lat])
    
    // 预测路径坐标（红色虚线）
    const predCoords = prediction.value.map(p => [p.lon, p.lat])
    
    // 计算坐标范围
    const allCoords = [...historyCoords, ...predCoords]
    let minLon = 180, maxLon = -180, minLat = 90, maxLat = -90
    if (allCoords.length > 0) {
      allCoords.forEach(([lon, lat]) => {
        if (lon && lat) {
          minLon = Math.min(minLon, lon)
          maxLon = Math.max(maxLon, lon)
          minLat = Math.min(minLat, lat)
          maxLat = Math.max(maxLat, lat)
        }
      })
    }
    
    const series = []
    
    // 历史路径（蓝色实线）
    if (historyCoords.length > 0) {
      series.push({
        name: '历史路径',
        type: 'line',
        data: historyCoords,
        lineStyle: { color: '#4ecdc4', width: 3, type: 'solid' },
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: { color: '#4ecdc4' }
      })
    }
    
    // 预测路径（红色虚线）
    if (predCoords.length > 0) {
      series.push({
        name: 'LSTM预测路径',
        type: 'line',
        data: predCoords,
        lineStyle: { color: '#ff6b6b', width: 3, type: 'dashed' },
        symbol: 'circle',
        symbolSize: 10,
        itemStyle: { color: '#ff6b6b' },
        label: { 
          show: true, 
          formatter: (params) => `+${prediction.value[params.dataIndex]?.hour}h`, 
          position: 'top',
          fontSize: 11,
          backgroundColor: 'rgba(255,107,107,0.7)',
          padding: [2, 6, 2, 6],
          borderRadius: 12,
          color: '#fff'
        }
      })
    }
    
    const option = {
      title: { text: `${typhoonName.value} 台风路径预测`, left: 'center' },
      tooltip: { trigger: 'item', formatter: (params) => {
        const [lon, lat] = params.value
        return `${params.seriesName}<br/>经度: ${lon.toFixed(2)}°<br/>纬度: ${lat.toFixed(2)}°`
      }},
      legend: { data: series.map(s => s.name), bottom: 5 },
      grid: { top: 60, bottom: 50, left: 60, right: 40, containLabel: true },
      xAxis: { 
        type: 'value', 
        name: '经度 (°E)',
        nameLocation: 'middle',
        nameGap: 35,
        min: minLon !== 180 ? Math.floor(minLon - 2) : 100,
        max: maxLon !== -180 ? Math.ceil(maxLon + 2) : 140,
        axisLabel: { formatter: '{value}°' }
      },
      yAxis: { 
        type: 'value', 
        name: '纬度 (°N)',
        nameLocation: 'middle',
        nameGap: 45,
        min: minLat !== 90 ? Math.floor(minLat - 2) : 10,
        max: maxLat !== -90 ? Math.ceil(maxLat + 2) : 30,
        axisLabel: { formatter: '{value}°' }
      },
      series: series
    }
    
    mapChart.setOption(option)
    console.log('地图渲染完成')
  } catch (e) {
    console.error('地图渲染错误:', e)
  }
}

// 渲染风速图表（只显示预测值）
const renderWindChart = () => {
  if (!windChartRef.value) return
  
  if (windChart) {
    windChart.dispose()
    windChart = null
  }
  
  if (!prediction.value || prediction.value.length === 0) return
  
  try {
    windChart = echarts.init(windChartRef.value)
    
    windChart.setOption({
      title: { text: `${typhoonName.value} 风速变化预测`, left: 'center' },
      tooltip: { trigger: 'axis' },
      grid: { top: 50, bottom: 20, left: 50, right: 20 },
      xAxis: { 
        type: 'category', 
        data: prediction.value.map(p => `+${p.hour}h`), 
        name: '时效',
        axisLabel: { rotate: 0 }
      },
      yAxis: { type: 'value', name: '风速(kt)', min: 0 },
      series: [{
        type: 'line',
        data: prediction.value.map(p => p.wind),
        name: 'LSTM预测风速',
        lineStyle: { color: '#ff6b6b', width: 3 },
        areaStyle: { opacity: 0.2, color: '#ff6b6b' },
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: { color: '#ff6b6b' },
        label: { show: true, position: 'top', fontSize: 11 }
      }]
    })
  } catch (e) {
    console.error('风速图渲染错误:', e)
  }
}

// 渲染气压图表（只显示预测值）
const renderPressureChart = () => {
  if (!pressureChartRef.value) return
  
  if (pressureChart) {
    pressureChart.dispose()
    pressureChart = null
  }
  
  if (!prediction.value || prediction.value.length === 0) return
  
  try {
    pressureChart = echarts.init(pressureChartRef.value)
    
    pressureChart.setOption({
      title: { text: `${typhoonName.value} 气压变化预测`, left: 'center' },
      tooltip: { trigger: 'axis' },
      grid: { top: 50, bottom: 20, left: 50, right: 20 },
      xAxis: { 
        type: 'category', 
        data: prediction.value.map(p => `+${p.hour}h`), 
        name: '时效',
        axisLabel: { rotate: 0 }
      },
      yAxis: { type: 'value', name: '气压(hPa)', inverse: true },
      series: [{
        type: 'line',
        data: prediction.value.map(p => p.pressure),
        name: 'LSTM预测气压',
        lineStyle: { color: '#4ecdc4', width: 3 },
        areaStyle: { opacity: 0.2, color: '#4ecdc4' },
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: { color: '#4ecdc4' },
        label: { show: true, position: 'bottom', fontSize: 11 }
      }]
    })
  } catch (e) {
    console.error('气压图渲染错误:', e)
  }
}

// 窗口大小变化时重绘
const handleResize = () => {
  mapChart?.resize()
  windChart?.resize()
  pressureChart?.resize()
}

onMounted(async () => {
  console.log('组件挂载，开始加载台风列表...')
  await loadTyphoons()
  console.log('台风列表加载完成，数量:', typhoonList.value.length)
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (mapChart) {
    mapChart.dispose()
    mapChart = null
  }
  if (windChart) {
    windChart.dispose()
    windChart = null
  }
  if (pressureChart) {
    pressureChart.dispose()
    pressureChart = null
  }
})
</script>

<style scoped>
.predict-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
  min-height: 100%;
}

.control-card {
  background: white;
  border-radius: 16px;
  padding: 20px 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.control-card h3 {
  margin: 0 0 16px 0;
  color: #2d3748;
}

.control-group {
  display: flex;
  gap: 16px;
  align-items: center;
  flex-wrap: wrap;
}

.typhoon-select {
  flex: 2;
  min-width: 250px;
  padding: 12px 16px;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  font-size: 14px;
  background: white;
  cursor: pointer;
}

.predict-btn, .refresh-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.predict-btn {
  background: linear-gradient(135deg, #48bb78, #38a169);
  color: white;
}

.predict-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(72, 187, 120, 0.4);
}

.refresh-btn {
  background: linear-gradient(135deg, #6c757d, #5a6268);
  color: white;
}

.refresh-btn:hover:not(:disabled) {
  transform: translateY(-2px);
}

.predict-btn:disabled, .refresh-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.tip-text {
  margin-top: 12px;
  padding: 8px 12px;
  background: #fff3cd;
  border-radius: 8px;
  color: #856404;
  font-size: 13px;
}

.loading-state {
  text-align: center;
  padding: 60px;
  background: white;
  border-radius: 16px;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #e2e8f0;
  border-top-color: #48bb78;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.result-card {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.chart-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.chart-card h4 {
  margin: 0 0 16px 0;
  color: #2d3748;
}

.chart-map {
  height: 400px;
  width: 100%;
}

.chart-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-small {
  height: 280px;
  width: 100%;
}

.data-card {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.data-card h4 {
  margin: 0 0 16px 0;
  color: #2d3748;
}

.table-wrapper {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th, .data-table td {
  padding: 12px;
  text-align: center;
  border-bottom: 1px solid #e8e8e8;
}

.data-table th {
  background: #f5f5f5;
  font-weight: 600;
}

.hour-cell {
  font-weight: 600;
  color: #48bb78;
}

.empty-state {
  text-align: center;
  padding: 80px;
  background: white;
  border-radius: 16px;
}

.empty-icon {
  font-size: 64px;
  display: block;
  margin-bottom: 16px;
}

@media (max-width: 768px) {
  .predict-container {
    padding: 16px;
  }
  
  .control-group {
    flex-direction: column;
  }
  
  .typhoon-select, .predict-btn, .refresh-btn {
    width: 100%;
  }
  
  .chart-row {
    grid-template-columns: 1fr;
  }
  
  .chart-map {
    height: 300px;
  }
}
</style>