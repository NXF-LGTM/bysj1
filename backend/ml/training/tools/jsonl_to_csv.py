#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
import argparse
import pandas as pd
from typing import Optional

def jsonl_to_csv(jsonl_file: str, csv_file: str = None, encoding: str = "utf-8") -> Optional[str]:
    """将JSONL文件转换为CSV文件"""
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
                import json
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
    """将CSV文件转换为JSONL文件"""
    if jsonl_file is None:
        base_name = os.path.splitext(csv_file)[0]
        jsonl_file = f"{base_name}.jsonl"
    
    print(f"正在将 {csv_file} 转换为 {jsonl_file}...")
    
    try:
        df = pd.read_csv(csv_file, encoding=encoding)
        
        with open(jsonl_file, "w", encoding=encoding) as f:
            for _, row in df.iterrows():
                record = row.to_dict()
                for key, value in record.items():
                    if pd.isna(value):
                        record[key] = None
                import json
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        
        print(f"转换成功! 共处理 {len(df)} 行数据")
        print(f"JSONL文件已保存至: {jsonl_file}")
        return jsonl_file
    except Exception as e:
        print(f"转换过程中出错: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="JSONL/CSV文件转换工具")
    parser.add_argument("input", help="输入文件路径")
    parser.add_argument("-o", "--output", help="输出文件路径")
    parser.add_argument("-f", "--from-format", choices=["jsonl", "csv"], default="jsonl", help="输入格式")
    parser.add_argument("-t", "--to-format", choices=["jsonl", "csv"], default="csv", help="输出格式")
    parser.add_argument("-e", "--encoding", default="utf-8", help="文件编码")
    
    args = parser.parse_args()
    
    if args.from_format == "jsonl" and args.to_format == "csv":
        jsonl_to_csv(args.input, args.output, args.encoding)
    elif args.from_format == "csv" and args.to_format == "jsonl":
        csv_to_jsonl(args.input, args.output, args.encoding)
    else:
        print(f"不支持的转换: {args.from_format} -> {args.to_format}")

if __name__ == "__main__":
    main()
