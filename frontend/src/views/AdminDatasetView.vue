<template>
  <div class="dataset-view">
    <div class="view-header">
      <h3>数据集管理</h3>
      <div class="header-actions">
        <div class="search-box">
          <input type="text" v-model="searchQuery" placeholder="搜索数据..." class="search-input" @input="handleSearch">
          <button class="search-btn" @click="handleSearch">搜索</button>
        </div>
        <button class="btn-primary" @click="showAddModal = true">添加数据</button>
      </div>
    </div>

    <!-- 数据表格 -->
    <div class="dataset-table" v-if="displayFields.length > 0">
      <table>
        <thead>
          <tr>
            <th @click="sortBy('id')" class="sortable">
              ID
              <span class="sort-indicator" v-if="sortField === 'id'">
                {{ sortOrder === 'asc' ? '↑' : '↓' }}
              </span>
            </th>
            <th v-for="field in displayFields" :key="field.field" @click="sortBy(field.field)" class="sortable">
              {{ field.display_name }}
              <span class="sort-indicator" v-if="sortField === field.field">
                {{ sortOrder === 'asc' ? '↑' : '↓' }}
              </span>
            </th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in paginatedDatasets" :key="item.id">
            <td>{{ item.id }}</td>
            <td v-for="field in displayFields" :key="field.field">
              <template v-if="field.data_type === 'image_url' || field.data_type === 'image'">
                <img v-if="item[field.field]" :src="item[field.field]" alt="图片" class="data-image">
                <span v-else>-</span>
              </template>
              <template v-else-if="field.data_type === 'video_url'">
                <video v-if="item[field.field]" :src="item[field.field]" controls class="data-video"></video>
                <span v-else>-</span>
              </template>
              <template v-else>
                {{ item[field.field] || '-' }}
              </template>
            </td>
            <td class="actions">
              <button class="btn-edit" @click="editItem(item)">编辑</button>
              <button class="btn-delete" @click="deleteItem(item.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- 显示列数信息 -->
      <div v-if="fields.length > 8" class="column-info">
        显示前 8 列，共 {{ fields.length }} 列
        <button class="btn-toggle-columns" @click="toggleShowAllColumns">
          {{ showAllColumns ? '显示前8列' : '显示所有列' }}
        </button>
      </div>
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="totalPages > 1">
      <button @click="prevPage" :disabled="currentPage <= 1">上一页</button>
      <span>第 {{ currentPage }} 页，共 {{ totalPages }} 页</span>
      <button @click="nextPage" :disabled="currentPage >= totalPages">下一页</button>
    </div>

    <!-- 空状态 -->
    <div v-if="sortedAndFilteredDatasets.length === 0 && !loading" class="empty-state">
      <p>{{ searchQuery ? '未找到匹配的数据' : '暂无数据' }}</p>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>

    <!-- 添加/编辑模态框 -->
    <div v-if="showAddModal || showEditModal" class="modal-overlay" @click="closeModal">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h4>{{ showAddModal ? '添加数据' : '编辑数据' }}</h4>
          <button class="close-btn" @click="closeModal">&times;</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="submitForm">
            <div v-for="field in fields" :key="field.field" class="form-group">
              <label :for="field.field">{{ field.display_name }}</label>

              <!-- 图片上传字段 -->
              <template v-if="field.data_type === 'image'">
                <input type="file" :ref="el => imageFileRefs[field.field] = el"
                  @change="handleImageChange($event, field.field)" accept="image/*" class="file-input" />
                <div v-if="imagePreviewUrls[field.field]" class="image-preview">
                  <img :src="imagePreviewUrls[field.field]" alt="预览图" class="preview-image" />
                  <button type="button" class="btn-clear" @click="clearImage(field.field)">
                    清除
                  </button>
                </div>
              </template>

              <!-- 普通输入字段 -->
              <template v-else>
                <input :id="field.field" :type="getInputType(field.data_type)" v-model="formData[field.field]"
                  :placeholder="`请输入${field.display_name}`"
                  :required="field.data_type !== 'image_url' && field.data_type !== 'video_url' && field.data_type !== 'image'" />
              </template>
            </div>
            <div class="form-actions">
              <button type="button" class="btn-cancel" @click="closeModal">取消</button>
              <button type="submit" class="btn-submit">{{ showAddModal ? '添加' : '更新' }}</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, watch, computed } from 'vue'
import http from '@/utils/http'

// 数据状态
const fields = ref([])
const datasets = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const totalCount = ref(0)

// 搜索和排序状态
const searchQuery = ref('')
const sortField = ref('')
const sortOrder = ref('asc')
const showAllColumns = ref(false)

// 模态框状态
const showAddModal = ref(false)
const showEditModal = ref(false)
const editingItem = ref(null)
const formData = reactive({})

// 图片上传相关状态
const imageFileRefs = ref({})
const selectedFiles = ref({})
const imagePreviewUrls = ref({})

// 计算显示的字段（限制8列）
const displayFields = computed(() => {
  if (showAllColumns.value || fields.value.length <= 8) {
    return fields.value
  }
  return fields.value.slice(0, 8)
})

// 排序和搜索后的数据集
const sortedAndFilteredDatasets = computed(() => {
  // 确保 datasets.value 是数组
  if (!datasets.value || !Array.isArray(datasets.value) || datasets.value.length === 0) {
    return []
  }
  
  let result = [...datasets.value]

  // 搜索过滤
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase().trim()
    result = result.filter(item => {
      // 搜索 ID
      if (item.id && item.id.toString().includes(query)) {
        return true
      }
      // 搜索所有显示字段
      return displayFields.value.some(field => {
        const value = item[field.field]
        if (value == null) return false
        return value.toString().toLowerCase().includes(query)
      })
    })
  }

  // 排序
  if (sortField.value && result.length > 0) {
    result.sort((a, b) => {
      let aVal = sortField.value === 'id' ? a.id : a[sortField.value]
      let bVal = sortField.value === 'id' ? b.id : b[sortField.value]

      if (aVal == null) aVal = ''
      if (bVal == null) bVal = ''

      if (typeof aVal === 'number' && typeof bVal === 'number') {
        return sortOrder.value === 'asc' ? aVal - bVal : bVal - aVal
      }

      aVal = aVal.toString().toLowerCase()
      bVal = bVal.toString().toLowerCase()

      if (sortOrder.value === 'asc') {
        return aVal.localeCompare(bVal)
      } else {
        return bVal.localeCompare(aVal)
      }
    })
  }

  return result
})

// 分页后的数据
const paginatedDatasets = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return sortedAndFilteredDatasets.value.slice(start, end)
})

// 总页数
const totalPages = computed(() => {
  return Math.ceil(sortedAndFilteredDatasets.value.length / pageSize.value)
})

// 排序方法
const sortBy = (field) => {
  if (sortField.value === field) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortField.value = field
    sortOrder.value = 'asc'
  }
}

// 搜索方法
const handleSearch = () => {
  currentPage.value = 1
}

// 切换显示所有列
const toggleShowAllColumns = () => {
  showAllColumns.value = !showAllColumns.value
}

// 获取字段信息
const getFields = async () => {
  try {
    const response = await http.get('/api/dataset/fields/')
    fields.value = response.data
    console.log('字段信息:', fields.value)
  } catch (error) {
    console.error('获取字段信息失败:', error)
    alert('获取字段信息失败')
  }
}

// 获取数据集列表
const getDatasets = async () => {
  loading.value = true
  try {
    const response = await http.get('/api/dataset/dataset/')
    console.log('API响应:', response.data)
    
    // API 直接返回数组
    if (Array.isArray(response.data)) {
      datasets.value = response.data
      totalCount.value = response.data.length
    } else if (response.data && response.data.results) {
      datasets.value = response.data.results
      totalCount.value = response.data.count
    } else {
      datasets.value = []
      totalCount.value = 0
    }
    
    console.log('数据集加载成功:', datasets.value.length, '条记录')
  } catch (error) {
    console.error('获取数据集失败:', error)
    datasets.value = []
    alert('获取数据集失败')
  } finally {
    loading.value = false
  }
}

// 添加数据
const addItem = async () => {
  try {
    const hasImageFields = fields.value.some(field => field.data_type === 'image')

    if (hasImageFields) {
      const formDataObj = new FormData()
      fields.value.forEach(field => {
        if (field.data_type === 'image') {
          const file = selectedFiles.value[field.field]
          if (file) {
            formDataObj.append(field.field, file)
          }
        } else {
          const value = formData[field.field]
          if (value !== undefined && value !== null && value !== '') {
            formDataObj.append(field.field, value)
          }
        }
      })
      await http.post('/api/dataset/dataset/', formDataObj)
    } else {
      const processedData = processFormData(formData)
      await http.post('/api/dataset/dataset/', processedData)
    }

    await getDatasets()
    closeModal()
    alert('添加成功')
  } catch (error) {
    console.error('添加失败:', error)
    alert('添加失败')
  }
}

// 更新数据
const updateItem = async () => {
  try {
    const hasImageFields = fields.value.some(field => field.data_type === 'image')

    if (hasImageFields) {
      const formDataObj = new FormData()
      fields.value.forEach(field => {
        if (field.data_type === 'image') {
          const file = selectedFiles.value[field.field]
          if (file) {
            formDataObj.append(field.field, file)
          }
        } else {
          const value = formData[field.field]
          if (value !== undefined && value !== null && value !== '') {
            formDataObj.append(field.field, value)
          }
        }
      })
      await http.put(`/api/dataset/dataset/${editingItem.value.id}/`, formDataObj)
    } else {
      const processedData = processFormData(formData)
      await http.put(`/api/dataset/dataset/${editingItem.value.id}/`, processedData)
    }

    await getDatasets()
    closeModal()
    alert('更新成功')
  } catch (error) {
    console.error('更新失败:', error)
    alert('更新失败')
  }
}

// 删除数据
const deleteItem = async (id) => {
  if (!confirm('确定要删除这条数据吗？')) {
    return
  }

  try {
    await http.delete(`/api/dataset/dataset/${id}/`)
    await getDatasets()
    alert('删除成功')
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败')
  }
}

// 编辑数据
const editItem = (item) => {
  editingItem.value = item
  Object.keys(formData).forEach(key => delete formData[key])
  clearAllImages()

  fields.value.forEach(field => {
    if (field.data_type === 'image') {
      if (item[field.field]) {
        imagePreviewUrls.value[field.field] = item[field.field]
      }
    } else {
      formData[field.field] = item[field.field] || ''
    }
  })
  showEditModal.value = true
}

// 提交表单
const submitForm = () => {
  if (showAddModal.value) {
    addItem()
  } else if (showEditModal.value) {
    updateItem()
  }
}

// 关闭模态框
const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  editingItem.value = null
  Object.keys(formData).forEach(key => delete formData[key])
  clearAllImages()
}

// 处理图片文件选择
const handleImageChange = (event, fieldName) => {
  const file = event.target.files[0]
  if (file) {
    selectedFiles.value[fieldName] = file
    imagePreviewUrls.value[fieldName] = URL.createObjectURL(file)
  }
}

// 清除单个图片
const clearImage = (fieldName) => {
  selectedFiles.value[fieldName] = null
  if (imagePreviewUrls.value[fieldName]) {
    URL.revokeObjectURL(imagePreviewUrls.value[fieldName])
    imagePreviewUrls.value[fieldName] = null
  }
  if (imageFileRefs.value[fieldName]) {
    imageFileRefs.value[fieldName].value = ''
  }
}

// 清除所有图片
const clearAllImages = () => {
  Object.keys(imagePreviewUrls.value).forEach(fieldName => {
    if (imagePreviewUrls.value[fieldName]) {
      URL.revokeObjectURL(imagePreviewUrls.value[fieldName])
    }
  })
  selectedFiles.value = {}
  imagePreviewUrls.value = {}
  Object.values(imageFileRefs.value).forEach(ref => {
    if (ref) ref.value = ''
  })
}

// 根据数据类型返回输入框类型
const getInputType = (dataType) => {
  switch (dataType) {
    case 'float':
    case 'int':
      return 'number'
    case 'image_url':
    case 'video_url':
      return 'url'
    default:
      return 'text'
  }
}

// 处理表单数据类型转换
const processFormData = (data) => {
  const processed = {}
  fields.value.forEach(field => {
    const value = data[field.field]
    if (value === undefined || value === null || value === '') {
      if (field.data_type === 'float' || field.data_type === 'int') {
        processed[field.field] = 0
      } else {
        processed[field.field] = ''
      }
    } else {
      if (field.data_type === 'float') {
        processed[field.field] = parseFloat(value) || 0
      } else if (field.data_type === 'int') {
        processed[field.field] = parseInt(value) || 0
      } else {
        processed[field.field] = String(value)
      }
    }
  })
  return processed
}

// 分页功能
const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

// 监听showAddModal变化
const initFormData = () => {
  Object.keys(formData).forEach(key => delete formData[key])
  fields.value.forEach(field => {
    formData[field.field] = field.data_type === 'float' ? 0 : ''
  })
}

// 组件挂载时获取数据
onMounted(async () => {
  await getFields()
  await getDatasets()
})

// 监听添加模态框状态变化
watch(() => showAddModal.value, (newVal) => {
  if (newVal) {
    initFormData()
  }
})
</script>

<style scoped>
.dataset-view {
  padding: 20px;
}

.view-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.view-header h3 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
}

.search-input {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  width: 200px;
  transition: border-color 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #1890ff;
}

.search-btn {
  padding: 8px 16px;
  background: #52c41a;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s;
}

.search-btn:hover {
  background: #73d13d;
}

.btn-primary {
  padding: 8px 16px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-primary:hover {
  background: #40a9ff;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

.dataset-table {
  margin: 20px 0;
  overflow-x: auto;
}

.dataset-table table {
  width: 100%;
  border-collapse: collapse;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.dataset-table th,
.dataset-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.dataset-table th {
  background: #f8f9fa;
  font-weight: 600;
  color: #333;
}

.dataset-table th.sortable {
  cursor: pointer;
  user-select: none;
  transition: background 0.3s;
}

.dataset-table th.sortable:hover {
  background: #e9ecef;
}

.sort-indicator {
  margin-left: 5px;
  font-size: 12px;
  color: #1890ff;
}

.dataset-table tr:hover {
  background: #f8f9fa;
}

.column-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  margin-top: 16px;
  background: #f8f9fa;
  border-radius: 4px;
  font-size: 14px;
  color: #666;
}

.btn-toggle-columns {
  padding: 6px 12px;
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: background 0.3s;
}

.btn-toggle-columns:hover {
  background: #5a6268;
}

.data-image {
  max-width: 60px;
  max-height: 60px;
  object-fit: cover;
  border-radius: 4px;
}

.data-video {
  max-width: 100px;
  max-height: 60px;
}

.actions {
  white-space: nowrap;
}

.btn-edit,
.btn-delete {
  padding: 4px 8px;
  margin: 0 2px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: background 0.3s;
}

.btn-edit {
  background: #52c41a;
  color: white;
}

.btn-edit:hover {
  background: #73d13d;
}

.btn-delete {
  background: #ff4d4f;
  color: white;
}

.btn-delete:hover {
  background: #ff7875;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin: 20px 0;
}

.pagination button {
  padding: 8px 16px;
  border: 1px solid #ddd;
  background: white;
  cursor: pointer;
  border-radius: 4px;
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 8px;
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #666;
}

.modal-body {
  padding: 20px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 500;
}

.form-group input, .form-group select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.btn-cancel,
.btn-submit {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-cancel {
  background: #6c757d;
  color: white;
}

.btn-submit {
  background: #007bff;
  color: white;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #666;
}

.image-preview {
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.preview-image {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border: 1px solid #e5e5e5;
  border-radius: 4px;
}

.btn-clear {
  padding: 4px 8px;
  border: 1px solid #e5e5e5;
  background: #fafafa;
  cursor: pointer;
  border-radius: 4px;
  font-size: 12px;
  transition: background 0.3s;
}

.btn-clear:hover {
  background: #f0f0f0;
}

.file-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  background: white;
  cursor: pointer;
}

.file-input:focus {
  outline: none;
  border-color: #1890ff;
}
</style>