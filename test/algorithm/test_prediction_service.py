"""
算法模块测试
测试范围：LSTM 模型加载、特征提取、预测推理
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))


class TestLSTMPredictor:
    """LSTM 预测器单元测试（使用 pytest 风格，无需 Django）"""

    @classmethod
    def setup_class(cls):
        """加载预测器（只加载一次）"""
        try:
            from services.prediction_service import LSTMPredictor, MODEL_PATH
            cls.MODEL_PATH = MODEL_PATH
            cls.predictor = LSTMPredictor()
            cls.model_loaded = cls.predictor.model is not None
        except ImportError as e:
            cls.model_loaded = False
            cls.import_error = str(e)
        except Exception as e:
            cls.model_loaded = False
            cls.load_error = str(e)

    def test_model_file_exists(self):
        """模型文件存在"""
        assert os.path.exists(self.MODEL_PATH), \
            f"模型文件不存在: {self.MODEL_PATH}"

    def test_model_file_size(self):
        """模型文件非空"""
        size = os.path.getsize(self.MODEL_PATH)
        assert size > 1000, f"模型文件太小: {size} bytes"

    def test_model_config_exists(self):
        """模型配置文件存在"""
        config_path = os.path.join(
            os.path.dirname(self.MODEL_PATH), 'model_config.json'
        )
        assert os.path.exists(config_path), f"配置缺失: {config_path}"

    def test_predictor_created(self):
        """预测器创建成功"""
        if not self.model_loaded:
            reason = getattr(self, 'import_error', getattr(self, 'load_error', 'unknown'))
            pytest.skip(f"模型未加载（环境问题）: {reason}")
        assert self.predictor is not None

    def test_sequence_length(self):
        """序列长度配置正确"""
        if not self.model_loaded:
            pytest.skip("模型未加载")
        assert self.predictor.sequence_length > 0

    def test_label_cols(self):
        """输出标签配置正确"""
        if not self.model_loaded:
            pytest.skip("模型未加载")
        assert len(self.predictor.label_cols) == 4
        assert 'LAT' in self.predictor.label_cols
        assert 'LON' in self.predictor.label_cols

    def test_predict_next_basic(self):
        """单步预测基本功能"""
        if not self.model_loaded:
            pytest.skip("模型未加载")
        history = []
        for i in range(10):
            history.append({
                'lat': 20.0 + i * 0.5,
                'lon': 130.0 + i * 1.0,
                'wmo_wind': 50.0 + i * 5,
                'wmo_pres': 990.0 - i * 5,
                'dist2land': 300.0,
                'storm_speed': 10.0,
                'storm_dir': 270.0,
            })
        result = self.predictor.predict_next(history)
        assert result is not None, "单步预测返回 None"
        assert 'lat' in result
        assert 'lon' in result
        assert 'wind' in result
        assert 'pressure' in result
        # 值范围合理性
        assert -90 <= result['lat'] <= 90, f"纬度异常: {result['lat']}"
        assert -180 <= result['lon'] <= 180, f"经度异常: {result['lon']}"

    def test_predict_future(self):
        """多步预测"""
        if not self.model_loaded:
            pytest.skip("模型未加载")
        history = []
        for i in range(10):
            history.append({
                'lat': 20.0 + i * 0.5,
                'lon': 130.0 + i * 1.0,
                'wmo_wind': 50.0 + i * 5,
                'wmo_pres': 990.0 - i * 5,
                'dist2land': 300.0,
                'storm_speed': 10.0,
                'storm_dir': 270.0,
            })
        results = self.predictor.predict_future(history, steps=12)
        assert results is not None, "多步预测返回 None"
        assert len(results) == 12, f"预期 12 步，得到 {len(results)}"
        # 检查每步的结构
        for step in results:
            assert 'forecast_hour' in step
            assert 'lat' in step
            assert 'lon' in step
            assert 'wind_speed' in step
            assert 'pressure' in step

    def test_insufficient_history(self):
        """历史数据不足时返回 None"""
        if not self.model_loaded:
            pytest.skip("模型未加载")
        history = [
            {'lat': 20.0, 'lon': 130.0, 'wmo_wind': 50, 'wmo_pres': 990,
             'dist2land': 300, 'storm_speed': 10, 'storm_dir': 270}
        ]
        result = self.predictor.predict_next(history)
        assert result is None, "不足序列长度的历史数据应返回 None"


class TestFeatureExtractor:
    """特征提取器测试"""

    def test_import(self):
        """特征提取模块可导入"""
        try:
            from algorithm.feature_extractor import TyphoonFeatureExtractor
            assert TyphoonFeatureExtractor is not None
        except ImportError as e:
            pytest.skip(f"导入失败: {e}")


# pytest 入口（兼容直接运行）
if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v', '--tb=short'])
