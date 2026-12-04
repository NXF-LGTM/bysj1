"""
台风查询功能测试
测试范围：台风列表、历史轨迹
"""
from django.test import TestCase
from rest_framework.test import APIClient
from database.models import Dataset


class TyphoonListTest(TestCase):
    """台风列表 API"""

    def setUp(self):
        self.client = APIClient()
        for i in range(3):
            Dataset.objects.create(
                SID=f'LIST{i+1:03d}',
                NAME=f'LIST_TYPHOON_{i+1}',
                ISO_TIME=f'2024-06-{i+1:02d}T00:00:00Z',
                LAT=15.0 + i, LON=130.0 + i,
                WMO_WIND=40.0, WMO_PRES=990.0,
                DIST2LAND=200.0, STORM_SPEED=8.0,
                STORM_DIR=270.0, INTENSITY_CLASS='热带风暴'
            )

    def test_list_returns_200(self):
        """列表返回 200"""
        resp = self.client.get('/api/prediction/typhoons/')
        self.assertEqual(resp.status_code, 200)

    def test_list_contains_id_and_name(self):
        """每个台风有 id 和 name 字段"""
        resp = self.client.get('/api/prediction/typhoons/')
        for t in resp.json()['data']:
            self.assertIn('id', t)
            self.assertIn('name', t)

    def test_list_deduplicates(self):
        """同 SID 的去重"""
        Dataset.objects.create(
            SID='LIST001', NAME='LIST_TYPHOON_1',
            ISO_TIME='2024-06-01T06:00:00Z',
            LAT=15.5, LON=130.5, WMO_WIND=45.0, WMO_PRES=985.0,
            DIST2LAND=210.0, STORM_SPEED=9.0, STORM_DIR=275.0,
            INTENSITY_CLASS='热带风暴'
        )
        resp = self.client.get('/api/prediction/typhoons/')
        typhoons = resp.json()['data']
        ids = [t['id'] for t in typhoons]
        self.assertEqual(len(ids), len(set(ids)), '台风 ID 不重复')


class TyphoonTrackTest(TestCase):
    """台风轨迹 API"""

    def setUp(self):
        self.client = APIClient()
        for i in range(8):
            Dataset.objects.create(
                SID='TRACK001', NAME='TRACK_TYPHOON',
                ISO_TIME=f'2024-07-{i+1:02d}T00:00:00Z',
                LAT=20.0 + i * 0.5, LON=130.0 + i * 1.0,
                WMO_WIND=50.0 + i * 5, WMO_PRES=990.0 - i * 5,
                DIST2LAND=300.0, STORM_SPEED=10.0,
                STORM_DIR=270.0, INTENSITY_CLASS='一级台风'
            )

    def test_track_has_points(self):
        """轨迹包含点坐标"""
        resp = self.client.get('/api/prediction/typhoons/TRACK001/track/')
        data = resp.json()
        self.assertEqual(data['code'], 200)
        points = data['data']['points']
        self.assertEqual(len(points), 8)
        self.assertIn('lat', points[0])
        self.assertIn('lon', points[0])

    def test_track_has_wind_and_pressure(self):
        """轨迹点包含风速和气压"""
        resp = self.client.get('/api/prediction/typhoons/TRACK001/track/')
        points = resp.json()['data']['points']
        self.assertIsNotNone(points[0].get('wind'))
        self.assertIsNotNone(points[0].get('pressure'))

    def test_track_ordered_by_time(self):
        """轨迹按时间排序"""
        resp = self.client.get('/api/prediction/typhoons/TRACK001/track/')
        times = [p['time'] for p in resp.json()['data']['points']]
        self.assertEqual(times, sorted(times))

    def test_track_not_found(self):
        """不存在的台风返回 404"""
        resp = self.client.get('/api/prediction/typhoons/NOEXIST/track/')
        self.assertEqual(resp.status_code, 404)
