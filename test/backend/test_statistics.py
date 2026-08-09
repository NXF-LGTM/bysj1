"""
台风统计分析测试
测试范围：台风统计数据、年度趋势、强度分布
"""
from django.test import TestCase
from rest_framework.test import APIClient
from database.models import Dataset


class StatisticsTest(TestCase):
    """统计 API"""

    def setUp(self):
        self.client = APIClient()
        # 多个台风，多年份，多种强度
        data = [
            ('STAT01', 'TY_A', '2020-06-01T00:00:00Z', 20.0, 130.0, 50.0, 980.0, '热带风暴'),
            ('STAT01', 'TY_A', '2020-06-01T06:00:00Z', 20.5, 131.0, 55.0, 975.0, '一级台风'),
            ('STAT01', 'TY_A', '2020-06-02T00:00:00Z', 21.0, 132.0, 60.0, 970.0, '一级台风'),
            ('STAT02', 'TY_B', '2021-08-01T00:00:00Z', 15.0, 125.0, 70.0, 960.0, '二级台风'),
            ('STAT02', 'TY_B', '2021-08-02T00:00:00Z', 16.0, 126.0, 80.0, 950.0, '三级台风'),
            ('STAT03', 'TY_C', '2021-09-01T00:00:00Z', 10.0, 140.0, 100.0, 920.0, '四级台风'),
        ]
        for sid, name, time, lat, lon, wind, pres, cls in data:
            Dataset.objects.create(
                SID=sid, NAME=name, ISO_TIME=time,
                LAT=lat, LON=lon, WMO_WIND=wind, WMO_PRES=pres,
                DIST2LAND=200.0, STORM_SPEED=10.0,
                STORM_DIR=270.0, INTENSITY_CLASS=cls
            )

    def test_summary_counts(self):
        """汇总统计：台风数、记录数"""
        resp = self.client.get('/api/prediction/statistics/')
        summary = resp.json()['data']['summary']
        self.assertEqual(summary['total_typhoons'], 3)
        self.assertEqual(summary['total_records'], 6)

    def test_max_wind_min_pressure(self):
        """统计最大风速和最低气压"""
        resp = self.client.get('/api/prediction/statistics/')
        summary = resp.json()['data']['summary']
        self.assertEqual(summary['max_wind'], 100.0)
        self.assertEqual(summary['min_pressure'], 920.0)

    def test_yearly_data(self):
        """年度统计非空"""
        resp = self.client.get('/api/prediction/statistics/')
        yearly = resp.json()['data']['yearly']
        self.assertGreaterEqual(len(yearly), 2)
        # 验证数据结构
        self.assertIn('year', yearly[0])
        self.assertIn('count', yearly[0])

    def test_intensity_data(self):
        """强度分布非空"""
        resp = self.client.get('/api/prediction/statistics/')
        intensity = resp.json()['data']['intensity']
        self.assertGreaterEqual(len(intensity), 2)
        self.assertIn('name', intensity[0])
        self.assertIn('value', intensity[0])

    def test_empty_dataset(self):
        """空数据库时不报错"""
        Dataset.objects.all().delete()
        resp = self.client.get('/api/prediction/statistics/')
        self.assertEqual(resp.status_code, 200)
        summary = resp.json()['data']['summary']
        self.assertEqual(summary['total_typhoons'], 0)
