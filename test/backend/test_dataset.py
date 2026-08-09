"""
数据集模块测试
测试范围：数据集列表、字段信息、分页、CRUD
"""
from django.test import TestCase
from rest_framework.test import APIClient
from database.models import Dataset


class DatasetAPITest(TestCase):
    """数据集 API 测试"""

    def setUp(self):
        self.client = APIClient()
        # 创建几条测试数据
        self.d1 = Dataset.objects.create(
            SID='TEST001', NAME='TEST_TYPHOON_1', ISO_TIME='2024-01-01T00:00:00Z',
            LAT=20.0, LON=130.0, WMO_WIND=50.0, WMO_PRES=980.0,
            DIST2LAND=300.0, STORM_SPEED=10.0, STORM_DIR=270.0,
            INTENSITY_CLASS='热带风暴'
        )
        self.d2 = Dataset.objects.create(
            SID='TEST002', NAME='TEST_TYPHOON_2', ISO_TIME='2024-01-02T00:00:00Z',
            LAT=22.0, LON=135.0, WMO_WIND=80.0, WMO_PRES=950.0,
            DIST2LAND=500.0, STORM_SPEED=15.0, STORM_DIR=280.0,
            INTENSITY_CLASS='一级台风'
        )

    def test_dataset_list(self):
        """获取数据集列表（返回 JSON 数组）"""
        resp = self.client.get('/api/dataset/dataset/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 2)

    def test_dataset_pagination(self):
        """数据集分页"""
        resp = self.client.get('/api/dataset/dataset/?page=1&page_size=1')
        self.assertEqual(resp.status_code, 200)

    def test_dataset_create(self):
        """创建新记录"""
        resp = self.client.post('/api/dataset/dataset/', {
            'SID': 'TEST003',
            'NAME': 'TEST_TYPHOON_3',
            'ISO_TIME': '2024-01-03T00:00:00Z',
            'LAT': 25.0, 'LON': 140.0,
            'WMO_WIND': 60.0, 'WMO_PRES': 970.0,
            'DIST2LAND': 400.0, 'STORM_SPEED': 12.0,
            'STORM_DIR': 260.0, 'INTENSITY_CLASS': '热带风暴'
        }, format='json')
        self.assertIn(resp.status_code, [200, 201])
        self.assertTrue(Dataset.objects.filter(SID='TEST003').exists())

    def test_dataset_update(self):
        """更新记录"""
        resp = self.client.put(f'/api/dataset/dataset/{self.d1.id}/', {
            'SID': 'TEST001',
            'NAME': 'UPDATED_TYPHOON',
            'ISO_TIME': '2024-01-01T00:00:00Z',
            'LAT': 21.0, 'LON': 131.0,
            'WMO_WIND': 55.0, 'WMO_PRES': 975.0,
            'DIST2LAND': 310.0, 'STORM_SPEED': 11.0,
            'STORM_DIR': 275.0, 'INTENSITY_CLASS': '一级台风'
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        self.d1.refresh_from_db()
        self.assertEqual(self.d1.NAME, 'UPDATED_TYPHOON')

    def test_dataset_delete(self):
        """删除记录"""
        resp = self.client.delete(f'/api/dataset/dataset/{self.d1.id}/')
        self.assertEqual(resp.status_code, 204)
        self.assertFalse(Dataset.objects.filter(id=self.d1.id).exists())

    def test_dataset_fields(self):
        """获取字段信息"""
        resp = self.client.get('/api/dataset/fields/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIsInstance(data, list)
        # 应包含 SID, NAME, LAT, LON 等字段
        field_names = [f['field'] for f in data]
        self.assertIn('SID', field_names)
        self.assertIn('NAME', field_names)
        self.assertIn('LAT', field_names)
        self.assertIn('LON', field_names)


class DatasetModelTest(TestCase):
    """Dataset 模型单元测试"""

    def test_create_record(self):
        """创建单条记录"""
        d = Dataset.objects.create(
            SID='MODEL001', NAME='MODEL_TYPHOON',
            ISO_TIME='2024-06-01T00:00:00Z',
            LAT=15.0, LON=-150.0
        )
        self.assertIsNotNone(d.id)
        self.assertEqual(d.SID, 'MODEL001')

    def test_str_representation(self):
        """__str__ 方法测试"""
        d = Dataset.objects.create(
            SID='STR001', NAME='STR_TYPHOON',
            ISO_TIME='2024-07-01T00:00:00Z',
        )
        self.assertIn('STR001', str(d))
