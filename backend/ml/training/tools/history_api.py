#!/usr/bin/env python
# -*- coding: utf-8 -*-

import requests
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
import os
import json

# 获取项目根目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRAINING_ROOT = os.path.dirname(SCRIPT_DIR)
BACKEND_ROOT = os.path.dirname(os.path.dirname(TRAINING_ROOT))
project_root = BACKEND_ROOT

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class HistoryAPI:
    """台风预测历史记录API客户端"""

    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        """
        初始化API客户端

        Args:
            base_url: API基础URL，默认8000端口（FastAPI服务）
        """
        self.base_url = base_url.rstrip("/")
        self.api_endpoint = f"{self.base_url}/api/history"
        logger.info(f"历史记录API客户端初始化: {self.base_url}")

    def add_record(
        self,
        input_data: str,
        result: str,
        comment: Optional[str] = None,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        添加预测历史记录

        Args:
            input_data: 输入数据（台风参数JSON字符串）
            result: 预测结果（JSON字符串）
            comment: 备注（可选）
            image_path: 图片文件路径（可选）
            video_path: 视频文件路径（可选）
            timeout: 请求超时时间（秒）

        Returns:
            API响应数据
        """
        # 准备表单数据
        form_data = {
            "input": input_data,
            "result": result,
        }

        if comment:
            form_data["comment"] = comment

        # 准备文件数据
        files = {}

        try:
            # 处理图片文件
            if image_path and os.path.exists(image_path):
                files["image"] = ("image.jpg", open(image_path, "rb"), "image/jpeg")

            # 处理视频文件
            if video_path and os.path.exists(video_path):
                files["video"] = ("video.mp4", open(video_path, "rb"), "video/mp4")

            headers = {
                "User-Agent": "TyphoonPrediction/1.0.0",
                "Accept": "application/json",
            }

            logger.info(f"发送历史记录请求到: {self.api_endpoint}")
            response = requests.post(
                self.api_endpoint,
                data=form_data,
                files=files,
                headers=headers,
                timeout=timeout,
            )

            response.raise_for_status()
            data = response.json()

            if data.get("code") == 0 or data.get("success"):
                logger.info(f"历史记录保存成功")
                return data
            else:
                error_msg = data.get("message", data.get("error", "未知错误"))
                logger.warning(f"API返回错误: {error_msg}")
                return {"success": False, "error": error_msg}

        except requests.Timeout:
            logger.error("请求超时")
            return {"success": False, "error": "请求超时"}
        except requests.ConnectionError:
            logger.error("连接失败，请确保API服务正在运行")
            return {"success": False, "error": "连接失败，请确保API服务正在运行"}
        except requests.RequestException as e:
            logger.error(f"请求失败: {str(e)}")
            return {"success": False, "error": str(e)}
        finally:
            # 关闭文件句柄
            for file_obj in files.values():
                if hasattr(file_obj, "close"):
                    file_obj.close()
                elif isinstance(file_obj, tuple) and len(file_obj) > 1:
                    if hasattr(file_obj[1], "close"):
                        file_obj[1].close()

    def get_history(
        self,
        limit: int = 50,
        offset: int = 0,
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        获取历史记录列表

        Args:
            limit: 每页数量
            offset: 偏移量
            timeout: 请求超时时间

        Returns:
            历史记录列表
        """
        try:
            params = {"limit": limit, "offset": offset}
            
            response = requests.get(
                self.api_endpoint,
                params=params,
                timeout=timeout
            )
            
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.error(f"获取历史记录失败: {str(e)}")
            return {"success": False, "error": str(e), "data": []}

    def get_record(self, record_id: int, timeout: int = 30) -> Dict[str, Any]:
        """
        获取单条历史记录

        Args:
            record_id: 记录ID
            timeout: 请求超时时间

        Returns:
            历史记录详情
        """
        try:
            response = requests.get(
                f"{self.api_endpoint}/{record_id}",
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.error(f"获取记录失败: {str(e)}")
            return {"success": False, "error": str(e)}

    def delete_record(self, record_id: int, timeout: int = 30) -> Dict[str, Any]:
        """
        删除历史记录

        Args:
            record_id: 记录ID
            timeout: 请求超时时间

        Returns:
            删除结果
        """
        try:
            response = requests.delete(
                f"{self.api_endpoint}/{record_id}",
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.error(f"删除记录失败: {str(e)}")
            return {"success": False, "error": str(e)}

    def clear_history(self, timeout: int = 30) -> Dict[str, Any]:
        """
        清空历史记录

        Args:
            timeout: 请求超时时间

        Returns:
            操作结果
        """
        try:
            response = requests.delete(
                self.api_endpoint,
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            logger.error(f"清空历史记录失败: {str(e)}")
            return {"success": False, "error": str(e)}

    def test_connection(self) -> bool:
        """
        测试API连接

        Returns:
            连接是否正常
        """
        try:
            response = requests.get(f"{self.base_url}/api/health", timeout=5)
            return response.status_code == 200
        except:
            return False


def save_typhoon_prediction_history(
    input_params: Dict[str, float],
    prediction: Dict[str, float],
    algorithm: str = "lstm",
    comment: Optional[str] = None,
) -> bool:
    """
    保存台风预测历史记录的便捷函数

    Args:
        input_params: 输入参数（纬度、经度、风速、气压等）
        prediction: 预测结果
        algorithm: 使用的算法名称
        comment: 备注

    Returns:
        bool: 保存是否成功
    """
    try:
        # 格式化输入数据
        input_str = json.dumps({
            "algorithm": algorithm,
            "params": input_params,
            "timestamp": datetime.now().isoformat()
        }, ensure_ascii=False)
        
        # 格式化预测结果
        result_str = json.dumps({
            "prediction": prediction,
            "timestamp": datetime.now().isoformat()
        }, ensure_ascii=False)
        
        # 生成备注
        if comment is None:
            comment = f"台风预测 - {algorithm}算法 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        api = HistoryAPI()
        response = api.add_record(
            input_data=input_str,
            result=result_str,
            comment=comment,
        )
        
        return response.get("success", False)
        
    except Exception as e:
        logger.error(f"保存台风预测历史失败: {str(e)}")
        return False


def save_prediction_history(
    input_data: str,
    result: str,
    comment: Optional[str] = None,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
) -> bool:
    """
    保存预测历史记录的便捷函数（兼容原接口）

    Args:
        input_data: 输入数据
        result: 预测结果
        comment: 备注（可选）
        image_path: 图片文件路径（可选）
        video_path: 视频文件路径（可选）

    Returns:
        bool: 保存是否成功
    """
    try:
        api = HistoryAPI()
        response = api.add_record(
            input_data=input_data,
            result=result,
            comment=comment,
            image_path=image_path,
            video_path=video_path,
        )
        return response.get("success", False)
    except Exception as e:
        logger.error(f"保存预测历史失败: {str(e)}")
        return False


class LocalHistoryStorage:
    """本地历史记录存储（API不可用时的备选方案）"""
    
    def __init__(self, storage_path: str = None):
        if storage_path is None:
            storage_path = os.path.join(BACKEND_ROOT, "storage", "runs", "history", "predictions.json")
        
        self.storage_path = storage_path
        os.makedirs(os.path.dirname(storage_path), exist_ok=True)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """确保存储文件存在"""
        if not os.path.exists(self.storage_path):
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False)
    
    def add_record(self, input_data: str, result: str, comment: str = None) -> bool:
        """添加本地记录"""
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                records = json.load(f)
            
            record = {
                "id": len(records) + 1,
                "input": input_data,
                "result": result,
                "comment": comment,
                "created_at": datetime.now().isoformat()
            }
            records.insert(0, record)
            
            # 保留最近100条
            records = records[:100]
            
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
            
            logger.info(f"本地历史记录已保存: {self.storage_path}")
            return True
            
        except Exception as e:
            logger.error(f"保存本地历史记录失败: {str(e)}")
            return False
    
    def get_records(self, limit: int = 50) -> List[Dict]:
        """获取本地记录"""
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                records = json.load(f)
            return records[:limit]
        except Exception as e:
            logger.error(f"读取本地历史记录失败: {str(e)}")
            return []


def save_prediction_with_fallback(
    input_data: str,
    result: str,
    comment: Optional[str] = None,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
) -> bool:
    """
    保存预测历史（带本地备选方案）

    Args:
        input_data: 输入数据
        result: 预测结果
        comment: 备注
        image_path: 图片路径
        video_path: 视频路径

    Returns:
        是否保存成功
    """
    # 先尝试API保存
    try:
        api = HistoryAPI()
        if api.test_connection():
            response = api.add_record(
                input_data=input_data,
                result=result,
                comment=comment,
                image_path=image_path,
                video_path=video_path,
            )
            if response.get("success", False):
                return True
    except Exception as e:
        logger.warning(f"API保存失败: {e}")
    
    # 备选：本地保存
    storage = LocalHistoryStorage()
    return storage.add_record(input_data, result, comment)


# 使用示例
if __name__ == "__main__":
    print("=" * 60)
    print("历史记录API客户端测试")
    print("=" * 60)
    
    # 测试API连接
    api = HistoryAPI()
    if api.test_connection():
        print("✓ API连接正常")
        
        # 测试保存台风预测记录
        input_params = {
            "lat": 20.5,
            "lon": 135.0,
            "wind": 60.0,
            "pres": 980.0
        }
        prediction = {
            "pred_lat": 21.2,
            "pred_lon": 136.5,
            "pred_wind": 65.0,
            "pred_pres": 975.0
        }
        
        success = save_typhoon_prediction_history(
            input_params=input_params,
            prediction=prediction,
            algorithm="lstm",
            comment="测试预测记录"
        )
        
        if success:
            print("✓ 台风预测记录保存成功")
        else:
            print("❌ 台风预测记录保存失败")
            
        # 获取历史记录
        history = api.get_history(limit=10)
        print(f"历史记录数量: {len(history.get('data', []))}")
        
    else:
        print("❌ API连接失败")
        print("提示: 请先启动FastAPI服务")
        print("命令: python algorithm/template/visual/fastapi/fastapi_app_template.py")
        
        # 测试本地存储
        print("\n测试本地存储...")
        storage = LocalHistoryStorage()
        storage.add_record("测试输入", "测试结果", "本地测试")
        records = storage.get_records()
        print(f"本地记录数: {len(records)}")