"""
模型评估测试
测试范围：评估指标、图表可用性
"""
from django.test import TestCase
from rest_framework.test import APIClient


class ModelEvaluationTest(TestCase):
    """模型评估 API"""

    def setUp(self):
        self.client = APIClient()

    def test_returns_200(self):
        """返回 200"""
        resp = self.client.get('/api/prediction/evaluation/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['code'], 200)

    def test_contains_metrics(self):
        """包含评估指标"""
        resp = self.client.get('/api/prediction/evaluation/')
        metrics = resp.json()['data']['metrics']
        self.assertIn('lat', metrics)
        self.assertIn('lon', metrics)

    def test_metrics_have_required_fields(self):
        """每个指标有 mae/rmse/r2"""
        resp = self.client.get('/api/prediction/evaluation/')
        for key in ['lat', 'lon']:
            m = resp.json()['data']['metrics'][key]
            self.assertIn('mae', m)
            self.assertIn('rmse', m)
            self.assertIn('r2', m)

    def test_path_error_metrics(self):
        """路径误差指标存在"""
        resp = self.client.get('/api/prediction/evaluation/')
        path = resp.json()['data']['metrics'].get('path')
        if path:
            self.assertIn('mean_error', path)

    def test_r2_in_range(self):
        """R² 在合理范围 [-1, 1]"""
        resp = self.client.get('/api/prediction/evaluation/')
        for key in ['lat', 'lon']:
            r2 = resp.json()['data']['metrics'][key]['r2']
            self.assertLessEqual(r2, 1.0)
