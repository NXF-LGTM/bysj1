"""
api/serializers.py — 合并后的序列化器（用户 + 数据集）
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from database.models import Dataset, TyphoonPrediction
from database.dataset_config import dataset_info

User = get_user_model()


# ========================== 用户序列化器 ==========================
class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""

    class Meta:
        model = User
        fields = ["id", "username", "email", "role", "create_time"]


class UserCreateSerializer(serializers.ModelSerializer):
    """用户创建序列化器，包含密码字段"""

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class PasswordUpdateSerializer(serializers.Serializer):
    """密码更新序列化器"""

    userid = serializers.IntegerField(label="用户ID")
    current_password = serializers.CharField(write_only=True, label="当前密码")
    new_password = serializers.CharField(write_only=True, min_length=6, label="新密码")
    confirm_password = serializers.CharField(write_only=True, label="确认新密码")

    def validate_userid(self, value):
        try:
            user = User.objects.get(id=value)
            return value
        except User.DoesNotExist:
            raise serializers.ValidationError("用户不存在")

    def validate_current_password(self, value):
        userid = self.initial_data.get("userid")
        if userid:
            try:
                user = User.objects.get(id=userid)
                if not user.check_password(value):
                    raise serializers.ValidationError("当前密码不正确")
            except User.DoesNotExist:
                raise serializers.ValidationError("用户不存在")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("新密码和确认密码不一致")
        return attrs

    def save(self):
        userid = self.validated_data["userid"]
        user = User.objects.get(id=userid)
        user.set_password(self.validated_data["new_password"])
        user.save()
        return user


# ========================== 数据集序列化器 ==========================
class FlexibleFieldSerializer(serializers.Field):
    """灵活的字段序列化器，支持字符串和数组"""

    def to_internal_value(self, data):
        if isinstance(data, str) or isinstance(data, list):
            return data
        raise serializers.ValidationError("字段必须是字符串或数组")

    def to_representation(self, value):
        return value


class DatasetSerializer(serializers.ModelSerializer):
    """根据配置文件动态生成的数据集序列化器"""

    class Meta:
        model = Dataset
        fields = ["id"] + [field_config["field"] for field_config in dataset_info]


class DatasetFieldsSerializer(serializers.Serializer):
    """用于返回数据集字段信息的序列化器"""

    field = serializers.CharField()
    original = serializers.CharField()
    display_name = serializers.CharField()
    data_type = serializers.CharField()


class MapRequestSerializer(serializers.Serializer):
    """地图API请求参数序列化器"""

    name_original = serializers.CharField(required=True, max_length=100)
    value_original = serializers.CharField(required=True, max_length=100)

    def validate(self, data):
        name_original = data.get("name_original")
        value_original = data.get("value_original")
        name_exists = any(field["original"] == name_original for field in dataset_info)
        value_exists = any(field["original"] == value_original for field in dataset_info)
        if not name_exists:
            raise serializers.ValidationError({"name_original": f'字段 "{name_original}" 不存在'})
        if not value_exists:
            raise serializers.ValidationError({"value_original": f'字段 "{value_original}" 不存在'})
        return data


class MapDataItemSerializer(serializers.Serializer):
    name = serializers.CharField()
    value = serializers.FloatField()


class MapSeriesSerializer(serializers.Serializer):
    data = MapDataItemSerializer(many=True)


class MapResponseSerializer(serializers.Serializer):
    code = serializers.IntegerField()
    message = serializers.CharField()
    data = serializers.DictField()


class ErrorResponseSerializer(serializers.Serializer):
    code = serializers.IntegerField()
    message = serializers.CharField()
    error = serializers.CharField(required=False)
    details = serializers.DictField(required=False)


class ChartTypeSerializer(serializers.Serializer):
    value = serializers.CharField(required=True)


class ChartRequestSerializer(serializers.Serializer):
    chart_type = ChartTypeSerializer(required=True)
    group_original = serializers.CharField(required=True, max_length=100, allow_blank=True)
    name_original = FlexibleFieldSerializer(required=True)
    value_original = serializers.CharField(required=True, max_length=100, allow_blank=True)

    def validate(self, data):
        group_original = data.get("group_original")
        name_original = data.get("name_original")
        value_original = data.get("value_original")
        chart_type = data.get("chart_type", {}).get("value", "")
        available_fields = [field["original"] for field in dataset_info]

        if chart_type == "table":
            if isinstance(name_original, str):
                import json
                try:
                    name_original_list = json.loads(name_original)
                except (json.JSONDecodeError, TypeError):
                    raise serializers.ValidationError({"name_original": "table图表需要name_original为有效字段列表"})
            else:
                name_original_list = name_original
            if not isinstance(name_original_list, list):
                raise serializers.ValidationError({"name_original": "table图表需要name_original为字段列表"})
            for field_name in name_original_list:
                if field_name not in available_fields:
                    raise serializers.ValidationError({"name_original": f'字段 "{field_name}" 不存在'})
        elif chart_type == "word":
            if isinstance(name_original, str):
                import json
                try:
                    name_original_list = json.loads(name_original)
                except (json.JSONDecodeError, TypeError):
                    raise serializers.ValidationError({"name_original": "word图表需要name_original为有效字段列表"})
            else:
                name_original_list = name_original
            if not isinstance(name_original_list, list) or len(name_original_list) == 0:
                raise serializers.ValidationError({"name_original": "word图表需要name_original为非空字段列表"})
            for field_name in name_original_list:
                if field_name not in available_fields:
                    raise serializers.ValidationError({"name_original": f'字段 "{field_name}" 不存在'})
        else:
            if value_original == "":
                raise serializers.ValidationError({"value_original": "value_original不能为空"})
            if value_original not in available_fields:
                raise serializers.ValidationError({"value_original": f'字段 "{value_original}" 不存在'})
            if isinstance(name_original, str):
                if name_original == "":
                    raise serializers.ValidationError({"name_original": "name_original不能为空"})
                if name_original not in available_fields:
                    raise serializers.ValidationError({"name_original": f'字段 "{name_original}" 不存在'})
            elif isinstance(name_original, list):
                if len(name_original) == 0:
                    raise serializers.ValidationError({"name_original": "name_original数组不能为空"})
                for field_name in name_original:
                    if field_name not in available_fields:
                        raise serializers.ValidationError({"name_original": f'字段 "{field_name}" 不存在'})
            else:
                raise serializers.ValidationError({"name_original": "name_original必须是字符串或数组"})

        if group_original != "" and group_original not in available_fields:
            raise serializers.ValidationError({
                "group_original": f'字段 "{group_original}" 不存在，或使用空字符串表示只返回第一个分组'
            })
        return data


class ChartAxisSerializer(serializers.Serializer):
    type = serializers.CharField(help_text="轴类型")
    data = serializers.ListField(child=serializers.CharField(), required=False)


class ChartSeriesItemSerializer(serializers.Serializer):
    type = serializers.CharField()
    data = serializers.ListField(child=serializers.FloatField())


class ChartOptionSerializer(serializers.Serializer):
    xAxis = ChartAxisSerializer()
    yAxis = ChartAxisSerializer()
    series = ChartSeriesItemSerializer(many=True)


class ChartResponseSerializer(serializers.Serializer):
    code = serializers.IntegerField()
    message = serializers.CharField()
    data = serializers.DictField()
