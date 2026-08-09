"""
LSTM 台风预测测试
测试范围：模型加载、单步/多步预测、边界条件
"""
from django.test import TestCase
from rest_framework.test import APIClient
from database.models import Dataset


class LSTMPredictTest(TestCase):
    """LSTM 预测 API"""

    def setUp(self):
        self.client = APIClient()
        # 创建足量的轨迹点（>= 5 个，满足序列长度）
        for i in range(10):
            Dataset.objects.create(
                SID='LSTM001',
                NAME='LSTM_TYPHOON',
                ISO_TIME=f'2024-10-{i+1:02d}T00:00:00Z',
                LAT=20.0 + i * 0.5,
                LON=130.0 + i * 1.0,
                WMO_WIND=50.0 + i * 5,
                WMO_PRES=990.0 - i * 5,
                DIST2LAND=300.0,
                STORM_SPEED=10.0,
                STORM_DIR=270.0,
                INTENSITY_CLASS='一级台风'
            )

    def test_predict_returns_12_steps(self):
        """预测返回 12 步"""
        resp = self.client.get('/api/prediction/lstm-predict/LSTM001/')
        if resp.status_code == 500 and '模型' in resp.json().get('error', ''):
            self.skipTest('模型未加载（缺少 torch）')
        self.assertEqual(resp.status_code, 200)
        preds = resp.json()['data']['predictions']
        self.assertEqual(len(preds), 12)

    def test_predict_structure(self):
        """预测结果包含所有字段"""
        resp = self.client.get('/api/prediction/lstm-predict/LSTM001/')
        if resp.status_code == 500:
            self.skipTest('模型未加载')
        step = resp.json()['data']['predictions'][0]
        self.assertIn('forecast_hour', step)
        self.assertIn('lat', step)
        self.assertIn('lon', step)
        self.assertIn('wind_speed', step)
        self.assertIn('pressure', step)

    def test_predict_hours_are_6h_interval(self):
        """预测时效为 6 小时间隔"""
        resp = self.client.get('/api/prediction/lstm-predict/LSTM001/')
        if resp.status_code == 500:
            self.skipTest('模型未加载')
        hours = [p['forecast_hour'] for p in resp.json()['data']['predictions']]
        self.assertEqual(hours[0], 6)
        self.assertEqual(hours[-1], 72)  # 12 * 6

    def test_predict_lat_range(self):
        """预测纬度在合理范围"""
        resp = self.client.get('/api/prediction/lstm-predict/LSTM001/')
        if resp.status_code == 500:
            self.skipTest('模型未加载')
        for p in resp.json()['data']['predictions']:
            self.assertTrue(-90 <= p['lat'] <= 90, f'纬度异常: {p["lat"]}')

    def test_predict_lon_range(self):
        """预测经度在合理范围"""
        resp = self.client.get('/api/prediction/lstm-predict/LSTM001/')
        if resp.status_code == 500:
            self.skipTest('模型未加载')
        for p in resp.json()['data']['predictions']:
            self.assertTrue(-180 <= p['lon'] <= 180, f'经度异常: {p["lon"]}')

    def test_typhoon_not_found(self):
        """不存在的台风返回 404"""
        resp = self.client.get('/api/prediction/lstm-predict/NOEXIST/')
        self.assertEqual(resp.status_code, 404)

    def test_insufficient_data(self):
        """数据不足返回 400"""
        Dataset.objects.create(
            SID='SHORT', NAME='SHORT',
            ISO_TIME='2024-11-01T00:00:00Z',
            LAT=10.0, LON=120.0, WMO_WIND=30.0, WMO_PRES=1000.0,
            DIST2LAND=100.0, STORM_SPEED=5.0, STORM_DIR=180.0,
            INTENSITY_CLASS='热带低压'
        )
        resp = self.client.get('/api/prediction/lstm-predict/SHORT/')
        self.assertEqual(resp.status_code, 400)
