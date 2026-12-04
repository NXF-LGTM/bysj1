"""
台风对比分析测试
测试范围：多台风路径/风速/气压对比
"""
from django.test import TestCase
from rest_framework.test import APIClient
from database.models import Dataset


class TyphoonCompareTest(TestCase):
    """多台风对比 API"""

    def setUp(self):
        self.client = APIClient()
        # 台风 A
        for i in range(6):
            Dataset.objects.create(
                SID='CMP001', NAME='COMPARE_ALPHA',
                ISO_TIME=f'2024-08-{i+1:02d}T00:00:00Z',
                LAT=20.0 + i * 0.4, LON=130.0 + i * 0.8,
                WMO_WIND=50.0 + i * 4, WMO_PRES=990.0 - i * 4,
                DIST2LAND=300.0, STORM_SPEED=10.0,
                STORM_DIR=270.0, INTENSITY_CLASS='热带风暴'
            )
        # 台风 B
        for i in range(5):
            Dataset.objects.create(
                SID='CMP002', NAME='COMPARE_BETA',
                ISO_TIME=f'2024-09-{i+1:02d}T00:00:00Z',
                LAT=15.0 + i * 0.3, LON=125.0 + i * 0.6,
                WMO_WIND=40.0 + i * 3, WMO_PRES=995.0 - i * 3,
                DIST2LAND=200.0, STORM_SPEED=8.0,
                STORM_DIR=265.0, INTENSITY_CLASS='热带低压'
            )

    def test_compare_two(self):
        """对比两个台风"""
        resp = self.client.post('/api/prediction/typhoons/compare/', {
            'typhoon_ids': ['CMP001', 'CMP002']
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(len(data), 2)

    def test_compare_returns_coords(self):
        """对比结果包含坐标"""
        resp = self.client.post('/api/prediction/typhoons/compare/', {
            'typhoon_ids': ['CMP001']
        }, format='json')
        typhoon = resp.json()['data'][0]
        self.assertIn('coords', typhoon)
        self.assertGreater(len(typhoon['coords']), 0)
        self.assertEqual(len(typhoon['coords'][0]), 2)  # [lon, lat]

    def test_compare_returns_wind_data(self):
        """对比结果包含风速数据"""
        resp = self.client.post('/api/prediction/typhoons/compare/', {
            'typhoon_ids': ['CMP001']
        }, format='json')
        typhoon = resp.json()['data'][0]
        self.assertIn('wind', typhoon)
        self.assertEqual(len(typhoon['wind']), 6)

    def test_compare_returns_pressure_data(self):
        """对比结果包含气压数据"""
        resp = self.client.post('/api/prediction/typhoons/compare/', {
            'typhoon_ids': ['CMP001']
        }, format='json')
        typhoon = resp.json()['data'][0]
        self.assertIn('pressure', typhoon)

    def test_compare_empty_rejected(self):
        """空列表被拒绝"""
        resp = self.client.post('/api/prediction/typhoons/compare/', {
            'typhoon_ids': []
        }, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_compare_six_rejected(self):
        """超过5个被拒绝"""
        resp = self.client.post('/api/prediction/typhoons/compare/', {
            'typhoon_ids': ['A', 'B', 'C', 'D', 'E', 'F']
        }, format='json')
        self.assertEqual(resp.status_code, 400)
