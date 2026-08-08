#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
import csv
import argparse
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional


def jsonl_to_csv(jsonl_file: str, csv_file: str = None, encoding: str = "utf-8") -> Optional[str]:
    """
    将JSONL文件转换为CSV文件

    Args:
        jsonl_file: JSONL文件路径
        csv_file: 输出CSV文件路径，如果为None则自动生成
        encoding: 文件编码，默认为utf-8

    Returns:
        生成的CSV文件路径
    """
    if csv_file is None:
        base_name = os.path.splitext(jsonl_file)[0]
        csv_file = f"{base_name}.csv"

    print(f"正在将 {jsonl_file} 转换为 {csv_file}...")

    data = []
    with open(jsonl_file, "r", encoding=encoding) as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"警告: 第{line_num}行JSON解析失败: {e}")
                continue

    if not data:
        print("错误: JSONL文件为空或格式无效")
        return None

    try:
        df = pd.DataFrame(data)
        df.to_csv(csv_file, index=False, encoding=encoding)
        print(f"转换成功! 共处理 {len(df)} 行数据")
        print(f"CSV文件已保存至: {csv_file}")
        return csv_file
    except Exception as e:
        print(f"转换过程中出错: {e}")
        return None


def csv_to_jsonl(csv_file: str, jsonl_file: str = None, encoding: str = "utf-8") -> Optional[str]:
    """
    将CSV文件转换为JSONL文件

    Args:
        csv_file: CSV文件路径
        jsonl_file: 输出JSONL文件路径，如果为None则自动生成
        encoding: 文件编码

    Returns:
        生成的JSONL文件路径
    """
    if jsonl_file is None:
        base_name = os.path.splitext(csv_file)[0]
        jsonl_file = f"{base_name}.jsonl"

    print(f"正在将 {csv_file} 转换为 {jsonl_file}...")

    try:
        df = pd.read_csv(csv_file, encoding=encoding)
        
        with open(jsonl_file, "w", encoding=encoding) as f:
            for _, row in df.iterrows():
                record = row.to_dict()
                # 处理NaN值
                for key, value in record.items():
                    if pd.isna(value):
                        record[key] = None
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
        print(f"转换成功! 共处理 {len(df)} 行数据")
        print(f"JSONL文件已保存至: {jsonl_file}")
        return jsonl_file
    except Exception as e:
        print(f"转换过程中出错: {e}")
        return None


def batch_convert(input_dir: str, output_dir: str = None, 
                  input_format: str = "jsonl", output_format: str = "csv") -> List[str]:
    """
    批量转换目录中的所有文件

    Args:
        input_dir: 输入目录
        output_dir: 输出目录，如果为None则使用输入目录
        input_format: 输入格式 (jsonl 或 csv)
        output_format: 输出格式 (jsonl 或 csv)
    
    Returns:
        生成的文件路径列表
    """
    if output_dir is None:
        output_dir = input_dir
    
    os.makedirs(output_dir, exist_ok=True)
    
    extensions = [f".{input_format}"]
    files = []
    for ext in extensions:
        files.extend(Path(input_dir).glob(f"*{ext}"))
    
    results = []
    for file_path in files:
        if input_format == "jsonl" and output_format == "csv":
            output_path = Path(output_dir) / f"{file_path.stem}.csv"
            result = jsonl_to_csv(str(file_path), str(output_path))
        elif input_format == "csv" and output_format == "jsonl":
            output_path = Path(output_dir) / f"{file_path.stem}.jsonl"
            result = csv_to_jsonl(str(file_path), str(output_path))
        else:
            print(f"不支持的转换: {input_format} -> {output_format}")
            continue
        
        if result:
            results.append(result)
    
    return results


def convert_typhoon_data(input_path: str, output_path: str = None) -> Optional[str]:
    """
    专门用于台风数据转换的函数
    处理台风数据的特殊格式
    """
    if output_path is None:
        base_name = os.path.splitext(input_path)[0]
        output_path = f"{base_name}_converted.csv"
    
    print(f"正在转换台风数据: {input_path}")
    
    try:
        # 尝试读取JSONL格式的台风数据
        data = []
        with open(input_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                    # 标准化字段名
                    standardized = {}
                    for key, value in record.items():
                        # 转换为大写字段名
                        upper_key = key.upper()
                        standardized[upper_key] = value
                    data.append(standardized)
                except json.JSONDecodeError as e:
                    print(f"警告: 跳过无效行: {e}")
                    continue
        
        if not data:
            print("未找到有效数据")
            return None
        
        df = pd.DataFrame(data)
        
        # 确保必要的字段存在
        required_fields = ['LAT', 'LON', 'WMO_WIND', 'WMO_PRES', 'ISO_TIME']
        for field in required_fields:
            if field not in df.columns:
                print(f"警告: 缺少字段 {field}")
        
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"转换成功! 共 {len(df)} 条记录")
        print(f"输出文件: {output_path}")
        
        return output_path
        
    except Exception as e:
        print(f"转换失败: {e}")
        return None


def merge_csv_files(file_list: List[str], output_file: str, encoding: str = "utf-8") -> Optional[str]:
    """
    合并多个CSV文件

    Args:
        file_list: CSV文件路径列表
        output_file: 输出文件路径
        encoding: 文件编码

    Returns:
        合并后的文件路径
    """
    try:
        dfs = []
        for file_path in file_list:
            if os.path.exists(file_path):
                df = pd.read_csv(file_path, encoding=encoding)
                dfs.append(df)
                print(f"已读取: {file_path} ({len(df)} 行)")
            else:
                print(f"警告: 文件不存在 {file_path}")
        
        if not dfs:
            print("没有可合并的文件")
            return None
        
        merged_df = pd.concat(dfs, ignore_index=True)
        merged_df.to_csv(output_file, index=False, encoding=encoding)
        
        print(f"合并成功! 共 {len(merged_df)} 行数据")
        print(f"输出文件: {output_file}")
        return output_file
        
    except Exception as e:
        print(f"合并失败: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="JSONL/CSV文件转换工具")
    parser.add_argument("input", help="输入文件或目录路径")
    parser.add_argument("-o", "--output", help="输出文件路径")
    parser.add_argument("-f", "--from-format", choices=["jsonl", "csv"], default="jsonl", help="输入格式")
    parser.add_argument("-t", "--to-format", choices=["jsonl", "csv"], default="csv", help="输出格式")
    parser.add_argument("-e", "--encoding", default="utf-8", help="文件编码")
    parser.add_argument("-b", "--batch", action="store_true", help="批量转换模式")
    parser.add_argument("-m", "--merge", nargs="+", help="合并多个CSV文件")
    parser.add_argument("--typhoon", action="store_true", help="台风数据专用转换模式")
    
    args = parser.parse_args()
    
    # 合并模式
    if args.merge:
        merge_csv_files(args.merge, args.output or "merged.csv", args.encoding)
        return
    
    # 批量转换模式
    if args.batch:
        if os.path.isdir(args.input):
            batch_convert(args.input, args.output, args.from_format, args.to_format)
        else:
            print("批量模式需要输入目录路径")
        return
    
    # 台风数据专用转换
    if args.typhoon:
        convert_typhoon_data(args.input, args.output)
        return
    
    # 单文件转换
    if args.from_format == "jsonl" and args.to_format == "csv":
        jsonl_to_csv(args.input, args.output, args.encoding)
    elif args.from_format == "csv" and args.to_format == "jsonl":
        csv_to_jsonl(args.input, args.output, args.encoding)
    else:
        print(f"不支持的转换: {args.from_format} -> {args.to_format}")


if __name__ == "__main__":
    main()