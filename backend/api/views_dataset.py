"""
api/views_dataset.py — 数据集 CRUD + 图表/地图可视化 + 预测历史保存/查询
"""
from django.db import models
from rest_framework import viewsets, views, status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from database.models import Dataset, TyphoonPrediction
from api.serializers import (
    DatasetSerializer,
    DatasetFieldsSerializer,
    MapRequestSerializer,
    ChartRequestSerializer,
)
from database.dataset_config import dataset_info
from database.bigdata import (
    bigdata_use,
    hive_get_grouped_data,
    hive_get_aggregated_data,
    hive_get_distinct_values,
    hive_get_field_values_list,
)


# 统一配置：图表数据采样最大条数
CHART_DATA_MAX_COUNT = 50


# ============ 数据访问层：根据 bigdata_use 切换数据源 ============
def get_aggregated_map_data(name_field, value_field):
    if bigdata_use:
        results = hive_get_aggregated_data(name_field, value_field, "SUM")
        map_data = []
        for item in results:
            if item.get(name_field) and item.get("total_value") is not None:
                map_data.append({"name": item[name_field], "value": float(item["total_value"])})
        return map_data
    else:
        query_result = (
            Dataset.objects.values(name_field)
            .annotate(total_value=models.Sum(value_field))
            .order_by(name_field)
        )
        map_data = []
        for item in query_result:
            if item[name_field] and item["total_value"] is not None:
                map_data.append({"name": item[name_field], "value": float(item["total_value"])})
        return map_data


def get_chart_data_by_fields(name_field, value_field, group_field=None, group_value=None):
    if bigdata_use:
        results = hive_get_grouped_data(
            name_field, value_field, group_field, group_value, name_field
        )
        data_list = []
        for item in results:
            if item.get(name_field) and item.get(value_field) is not None:
                data_list.append({"x_value": str(item[name_field]), "y_value": float(item[value_field])})
        return data_list
    else:
        if group_field and group_value is not None:
            queryset = Dataset.objects.filter(**{group_field: group_value})
        else:
            queryset = Dataset.objects.all()
        all_data = queryset.values(name_field, value_field).order_by(name_field)
        data_list = []
        for item in all_data:
            if item[name_field] and item[value_field] is not None:
                data_list.append({"x_value": str(item[name_field]), "y_value": float(item[value_field])})
        return data_list


def get_distinct_group_values(group_field):
    if bigdata_use:
        return hive_get_distinct_values(group_field)
    return list(Dataset.objects.values_list(group_field, flat=True).distinct())


def get_table_data(query_fields, group_field=None, group_value=None):
    if bigdata_use:
        from database.bigdata import get_hive_table, execute_hive_query
        table = get_hive_table()
        field_str = ", ".join(query_fields)
        sql = f"SELECT {field_str} FROM {table}"
        if group_field and group_value is not None:
            sql += f" WHERE {group_field} = '{group_value}'"
        results = execute_hive_query(sql)
        table_rows = []
        for row in results:
            table_row = [str(row.get(field, "")) for field in query_fields]
            table_rows.append(table_row)
        return table_rows
    else:
        if group_field and group_value is not None:
            queryset = Dataset.objects.filter(**{group_field: group_value})
        else:
            queryset = Dataset.objects.all()
        table_data = queryset.values(*query_fields)
        table_rows = []
        for row in table_data:
            table_row = [str(row.get(field, "")) for field in query_fields]
            table_rows.append(table_row)
        return table_rows


def get_word_data(field_names, group_field=None, group_value=None):
    all_word_data = []
    if bigdata_use:
        for field_name in field_names:
            word_list = hive_get_field_values_list(field_name, group_field, group_value)
            for word in word_list:
                if word:
                    all_word_data.append(str(word))
    else:
        if group_field and group_value is not None:
            queryset = Dataset.objects.filter(**{group_field: group_value})
        else:
            queryset = Dataset.objects.all()
        for field_name in field_names:
            word_data = queryset.values_list(field_name, flat=True)
            for word in word_data:
                if word:
                    all_word_data.append(str(word))
    return all_word_data


def sample_data_by_arithmetic_sequence(data_list, max_count=CHART_DATA_MAX_COUNT):
    if len(data_list) <= max_count:
        return data_list
    step = len(data_list) / max_count
    sampled_data = []
    for i in range(max_count):
        index = int(i * step)
        if index < len(data_list):
            sampled_data.append(data_list[index])
    return sampled_data


# ============ 数据集 CRUD ============
class DatasetViewSet(viewsets.ModelViewSet):
    queryset = Dataset.objects.all()
    serializer_class = DatasetSerializer


class DatasetFieldsView(views.APIView):
    def get(self, request):
        serializer = DatasetFieldsSerializer(instance=dataset_info, many=True)
        return Response(serializer.data)


# ============ 地图数据 API ============
class MapView(views.APIView):
    @swagger_auto_schema(
        operation_summary="根据指定字段生成地图可视化数据",
        request_body=MapRequestSerializer,
        tags=["图表数据API"],
    )
    def post(self, request):
        try:
            serializer = MapRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {"code": 400, "message": "请求参数错误", "error": "参数验证失败", "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            validated_data = serializer.validated_data
            name_original = validated_data["name_original"]
            value_original = validated_data["value_original"]
            name_field = None
            value_field = None
            for field_info in dataset_info:
                if field_info["original"] == name_original:
                    name_field = field_info["field"]
                if field_info["original"] == value_original:
                    value_field = field_info["field"]
            map_data = get_aggregated_map_data(name_field, value_field)
            response_data = {
                "code": 200,
                "message": "获取地图数据成功",
                "data": {"series": [{"data": map_data}]},
            }
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"code": 500, "message": "服务器内部错误", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ============ 图表数据 API ============
class ChartView(views.APIView):
    @swagger_auto_schema(
        operation_summary="根据指定字段生成图表可视化配置",
        tags=["图表数据API"],
    )
    def post(self, request):
        try:
            serializer = ChartRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {"code": 400, "message": "请求参数错误", "error": "参数验证失败", "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            validated_data = serializer.validated_data
            chart_type = validated_data["chart_type"]["value"]
            group_original = validated_data["group_original"]
            name_original = validated_data["name_original"]
            value_original = validated_data["value_original"]

            group_field = None
            name_field = None
            value_field = None
            for field_info in dataset_info:
                if field_info["original"] == group_original:
                    group_field = field_info["field"]
                if isinstance(name_original, list):
                    if len(name_original) > 0 and field_info["original"] == name_original[0]:
                        name_field = field_info["field"]
                elif field_info["original"] == name_original:
                    name_field = field_info["field"]
                if field_info["original"] == value_original:
                    value_field = field_info["field"]

            if group_original == "":
                if chart_type in ["line", "bar", "pie", "scatter", "radar"]:
                    if name_field and value_field:
                        data_list = get_chart_data_by_fields(name_field, value_field)
                        sampled_data = sample_data_by_arithmetic_sequence(data_list)
                        x_axis_data = [item["x_value"] for item in sampled_data]
                        y_axis_data = [item["y_value"] for item in sampled_data]
                    else:
                        return Response(
                            {"code": 400, "message": "缺少必要的字段映射", "error": "name_field或value_field为空"},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                if isinstance(name_original, list):
                    name_original_parsed = name_original
                else:
                    name_original_parsed = [name_original]

                if chart_type in ["line", "bar"]:
                    chart_data = {
                        "xAxis": {"name": name_original_parsed[0] if name_original_parsed else "", "data": x_axis_data},
                        "yAxis": {"name": value_original},
                        "series": [{"type": chart_type, "data": y_axis_data}],
                    }
                elif chart_type == "pie":
                    pie_data = [{"name": str(n), "value": v} for n, v in zip(x_axis_data, y_axis_data)]
                    chart_data = {"series": [{"type": "pie", "data": pie_data}]}
                elif chart_type == "scatter":
                    scatter_data = [[i, v] for i, v in enumerate(y_axis_data)]
                    chart_data = {
                        "xAxis": {"name": name_original_parsed[0] if name_original_parsed else ""},
                        "yAxis": {"name": value_original},
                        "series": [{"type": "scatter", "data": scatter_data}],
                    }
                elif chart_type == "radar":
                    indicator_data = [{"name": str(n), "max": 100} for n in x_axis_data]
                    radar_data = [{"value": y_axis_data, "name": value_original}]
                    chart_data = {"radar": {"indicator": indicator_data}, "series": [{"type": "radar", "data": radar_data}]}
                elif chart_type == "table":
                    if isinstance(name_original_parsed, list):
                        query_fields = []
                        for field_name in name_original_parsed:
                            field_info = next((i for i in dataset_info if i["original"] == field_name), None)
                            if field_info:
                                query_fields.append(field_info["field"])
                        if query_fields:
                            table_rows = get_table_data(query_fields)
                            sampled_rows = sample_data_by_arithmetic_sequence(table_rows)
                            chart_data = {"columns": name_original_parsed, "data": sampled_rows}
                        else:
                            chart_data = {"columns": [], "data": []}
                    else:
                        chart_data = {"columns": [], "data": []}
                elif chart_type == "word":
                    if isinstance(name_original_parsed, list) and len(name_original_parsed) > 0:
                        field_names = []
                        for field_name in name_original_parsed:
                            field_info = next((i for i in dataset_info if i["original"] == field_name), None)
                            if field_info:
                                field_names.append(field_info["field"])
                        if field_names:
                            all_word_data = get_word_data(field_names)
                            unique_word_data = list(set(all_word_data))
                            sampled_word_data = sample_data_by_arithmetic_sequence(unique_word_data)
                            chart_data = {"name": ", ".join(name_original_parsed), "data": sampled_word_data}
                        else:
                            chart_data = {"name": ", ".join(name_original_parsed), "data": []}
                    else:
                        chart_data = {"name": "word", "data": []}
                else:
                    chart_data = {
                        "xAxis": {"name": name_original_parsed[0] if name_original_parsed else "", "data": x_axis_data},
                        "yAxis": {"name": value_original},
                        "series": [{"type": chart_type, "data": y_axis_data}],
                    }
            else:
                groups = get_distinct_group_values(group_field)
                chart_data = {}
                for group_value in groups:
                    if group_value:
                        if chart_type in ["line", "bar", "pie", "scatter", "radar"]:
                            if name_field and value_field:
                                data_list = get_chart_data_by_fields(name_field, value_field, group_field, group_value)
                                sampled_data = sample_data_by_arithmetic_sequence(data_list)
                                x_axis_data = [item["x_value"] for item in sampled_data]
                                y_axis_data = [item["y_value"] for item in sampled_data]
                            else:
                                continue
                        if isinstance(name_original, list):
                            name_original_parsed = name_original
                        else:
                            name_original_parsed = [name_original]

                        if chart_type in ["line", "bar"]:
                            group_option = {
                                "xAxis": {"name": name_original_parsed[0] if name_original_parsed else "", "data": x_axis_data},
                                "yAxis": {"name": value_original},
                                "series": [{"type": chart_type, "data": y_axis_data}],
                            }
                        elif chart_type == "pie":
                            pie_data = [{"name": str(n), "value": v} for n, v in zip(x_axis_data, y_axis_data)]
                            group_option = {"series": [{"type": "pie", "data": pie_data}]}
                        elif chart_type == "scatter":
                            scatter_data = [[i, v] for i, v in enumerate(y_axis_data)]
                            group_option = {
                                "xAxis": {"name": name_original_parsed[0] if name_original_parsed else ""},
                                "yAxis": {"name": value_original},
                                "series": [{"type": "scatter", "data": scatter_data}],
                            }
                        elif chart_type == "radar":
                            indicator_data = [{"name": str(n), "max": 100} for n in x_axis_data]
                            radar_data = [{"value": y_axis_data, "name": value_original}]
                            group_option = {
                                "radar": {"indicator": indicator_data},
                                "series": [{"type": "radar", "data": radar_data}],
                            }
                        elif chart_type == "table":
                            if isinstance(name_original_parsed, list):
                                query_fields = []
                                for field_name in name_original_parsed:
                                    field_info = next((i for i in dataset_info if i["original"] == field_name), None)
                                    if field_info:
                                        query_fields.append(field_info["field"])
                                if query_fields:
                                    table_rows = get_table_data(query_fields, group_field, group_value)
                                    sampled_rows = sample_data_by_arithmetic_sequence(table_rows)
                                    group_option = {"columns": name_original_parsed, "data": sampled_rows}
                                else:
                                    group_option = {"columns": [], "data": []}
                            else:
                                group_option = {"columns": [], "data": []}
                        elif chart_type == "word":
                            if isinstance(name_original_parsed, list) and len(name_original_parsed) > 0:
                                field_names = []
                                for field_name in name_original_parsed:
                                    field_info = next((i for i in dataset_info if i["original"] == field_name), None)
                                    if field_info:
                                        field_names.append(field_info["field"])
                                if field_names:
                                    all_word_data = get_word_data(field_names, group_field, group_value)
                                    unique_word_data = list(set(all_word_data))
                                    sampled_word_data = sample_data_by_arithmetic_sequence(unique_word_data)
                                    group_option = {"name": ", ".join(name_original_parsed), "data": sampled_word_data}
                                else:
                                    group_option = {"name": ", ".join(name_original_parsed), "data": []}
                            else:
                                group_option = {"name": "word", "data": []}
                        else:
                            group_option = {
                                "xAxis": {"name": name_original_parsed[0] if name_original_parsed else "", "data": x_axis_data},
                                "yAxis": {"name": value_original},
                                "series": [{"type": chart_type, "data": y_axis_data}],
                            }
                        chart_data[str(group_value)] = group_option
                if not chart_data:
                    chart_data = {
                        "empty": {
                            "xAxis": {"type": name_original, "data": []},
                            "yAxis": {"type": value_original},
                            "series": [{"type": chart_type, "data": []}],
                        }
                    }

            response_data = {"code": 200, "message": "获取图表数据成功", "data": chart_data}
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"code": 500, "message": "服务器内部错误", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ============ 预测结果保存 & 查询 ============
class SavePredictionView(views.APIView):
    def post(self, request):
        data = request.data
        typhoon_id = data.get('typhoon_id')
        typhoon_name = data.get('typhoon_name')
        predictions = data.get('predictions', [])
        try:
            saved_count = 0
            for pred in predictions:
                TyphoonPrediction.objects.create(
                    typhoon_id=typhoon_id,
                    typhoon_name=typhoon_name,
                    forecast_hour=pred.get('hour'),
                    pred_lat=pred.get('lat'),
                    pred_lon=pred.get('lon'),
                    pred_wind=pred.get('wind'),
                    pred_pressure=pred.get('pressure'),
                )
                saved_count += 1
            return Response({'code': 200, 'message': f'保存成功', 'data': {'saved_count': saved_count}})
        except Exception as e:
            return Response({'code': 500, 'error': str(e)}, status=500)


class GetPredictionHistoryView(views.APIView):
    def get(self, request):
        typhoon_id = request.query_params.get('typhoon_id')
        limit = int(request.query_params.get('limit', 50))
        queryset = TyphoonPrediction.objects.all()
        if typhoon_id:
            queryset = queryset.filter(typhoon_id=typhoon_id)
        predictions = queryset[:limit]
        data = [{
            'id': p.id,
            'typhoon_id': p.typhoon_id,
            'forecast_hour': p.forecast_hour,
            'pred_lat': p.pred_lat,
            'pred_lon': p.pred_lon,
            'pred_wind': p.pred_wind,
            'pred_pressure': p.pred_pressure,
            'prediction_time': p.prediction_time,
        } for p in predictions]
        return Response({'code': 200, 'data': data})
