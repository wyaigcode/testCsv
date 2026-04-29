#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV报表合并/拆分工具
支持多CSV文件合并（按列名对齐）和CSV文件拆分（按列值或按行数）
"""

import argparse
import os
import sys
import glob
import pandas as pd


def merge_csv(input_files, output_file, encoding="utf-8", sep=",", ignore_index=True):
    """
    合并多个CSV文件为一个文件，支持按列名自动对齐。

    Parameters:
        input_files: list[str] - 输入CSV文件路径列表，支持通配符
        output_file: str - 输出CSV文件路径
        encoding: str - 文件编码
        sep: str - CSV分隔符
        ignore_index: bool - 是否忽略原始索引
    """
    # 展开通配符
    resolved_files = []
    for pattern in input_files:
        matched = glob.glob(pattern)
        if not matched:
            print(f"[警告] 未匹配到文件: {pattern}")
        resolved_files.extend(sorted(matched))

    if not resolved_files:
        print("[错误] 没有找到任何输入文件")
        sys.exit(1)

    print(f"📂 准备合并 {len(resolved_files)} 个文件:")
    dataframes = []
    for f in resolved_files:
        try:
            df = pd.read_csv(f, encoding=encoding, sep=sep)
            print(f"  ✅ {f} ({len(df)} 行, {len(df.columns)} 列)")
            dataframes.append(df)
        except Exception as e:
            print(f"  ❌ {f} 读取失败: {e}")

    if not dataframes:
        print("[错误] 没有成功读取任何文件")
        sys.exit(1)

    # 按列名对齐合并（缺失列自动填充NaN）
    merged = pd.concat(dataframes, ignore_index=ignore_index, sort=False)

    # 确保输出目录存在
    out_dir = os.path.dirname(output_file)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    merged.to_csv(output_file, index=False, encoding=encoding, sep=sep)
    print(f"\n✅ 合并完成: {output_file} ({len(merged)} 行, {len(merged.columns)} 列)")
    print(f"   列名: {', '.join(merged.columns.tolist())}")


def split_by_column(input_file, column, output_dir="output", encoding="utf-8", sep=","):
    """
    按指定列的值拆分CSV文件，每个唯一值生成一个文件。

    Parameters:
        input_file: str - 输入CSV文件路径
        column: str - 用于拆分的列名
        output_dir: str - 输出目录
        encoding: str - 文件编码
        sep: str - CSV分隔符
    """
    df = pd.read_csv(input_file, encoding=encoding, sep=sep)
    print(f"📂 读取文件: {input_file} ({len(df)} 行, {len(df.columns)} 列)")

    if column not in df.columns:
        print(f"[错误] 列 '{column}' 不存在。可用列: {', '.join(df.columns.tolist())}")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    groups = df.groupby(column)
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    print(f"🔀 按列 '{column}' 拆分，共 {len(groups)} 个分组:\n")
    for value, group_df in groups:
        # 清理文件名中的非法字符
        safe_value = str(value).replace("/", "_").replace("\\", "_").replace(" ", "_")
        out_file = os.path.join(output_dir, f"{base_name}_{column}_{safe_value}.csv")
        group_df.to_csv(out_file, index=False, encoding=encoding, sep=sep)
        print(f"  ✅ {out_file} ({len(group_df)} 行)")

    print(f"\n✅ 拆分完成，共生成 {len(groups)} 个文件到 {output_dir}/")


def split_by_rows(input_file, rows_per_file, output_dir="output", encoding="utf-8", sep=","):
    """
    按行数拆分CSV文件。

    Parameters:
        input_file: str - 输入CSV文件路径
        rows_per_file: int - 每个文件的行数
        output_dir: str - 输出目录
        encoding: str - 文件编码
        sep: str - CSV分隔符
    """
    df = pd.read_csv(input_file, encoding=encoding, sep=sep)
    print(f"📂 读取文件: {input_file} ({len(df)} 行, {len(df.columns)} 列)")

    if rows_per_file <= 0:
        print("[错误] 每个文件的行数必须大于 0")
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    total_rows = len(df)
    num_files = (total_rows + rows_per_file - 1) // rows_per_file
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    print(f"🔀 按 {rows_per_file} 行拆分，将生成 {num_files} 个文件:\n")

    for i in range(num_files):
        start = i * rows_per_file
        end = min(start + rows_per_file, total_rows)
        chunk = df.iloc[start:end]

        out_file = os.path.join(output_dir, f"{base_name}_part{i + 1:03d}.csv")
        chunk.to_csv(out_file, index=False, encoding=encoding, sep=sep)
        print(f"  ✅ {out_file} (行 {start + 1}-{end})")

    print(f"\n✅ 拆分完成，共生成 {num_files} 个文件到 {output_dir}/")


def info_csv(input_file, encoding="utf-8", sep=","):
    """
    显示CSV文件基本信息。
    """
    df = pd.read_csv(input_file, encoding=encoding, sep=sep)
    print(f"📊 文件信息: {input_file}")
    print(f"   行数: {len(df)}")
    print(f"   列数: {len(df.columns)}")
    print(f"   列名: {', '.join(df.columns.tolist())}")
    print(f"\n   各列数据类型:")
    for col in df.columns:
        unique_count = df[col].nunique()
        null_count = df[col].isnull().sum()
        print(f"     {col}: {df[col].dtype} (唯一值: {unique_count}, 空值: {null_count})")
    print(f"\n   前5行预览:")
    print(df.head().to_string(index=False))


def main():
    parser = argparse.ArgumentParser(
        description="🔧 CSV报表合并/拆分工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 合并多个CSV文件
  python csv_tool.py merge -i file1.csv file2.csv -o merged.csv
  python csv_tool.py merge -i data/*.csv -o all_data.csv

  # 按列值拆分CSV
  python csv_tool.py split-col -i data.csv -c 部门 -o output/

  # 按行数拆分CSV
  python csv_tool.py split-rows -i data.csv -n 100 -o output/

  # 查看CSV文件信息
  python csv_tool.py info -i data.csv
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="操作命令")

    # ---- merge 子命令 ----
    merge_parser = subparsers.add_parser("merge", help="合并多个CSV文件")
    merge_parser.add_argument("-i", "--input", nargs="+", required=True, help="输入CSV文件（支持通配符）")
    merge_parser.add_argument("-o", "--output", default="merged.csv", help="输出文件路径 (默认: merged.csv)")
    merge_parser.add_argument("--encoding", default="utf-8", help="文件编码 (默认: utf-8)")
    merge_parser.add_argument("--sep", default=",", help="CSV分隔符 (默认: ,)")

    # ---- split-col 子命令 ----
    split_col_parser = subparsers.add_parser("split-col", help="按列值拆分CSV文件")
    split_col_parser.add_argument("-i", "--input", required=True, help="输入CSV文件")
    split_col_parser.add_argument("-c", "--column", required=True, help="用于拆分的列名")
    split_col_parser.add_argument("-o", "--output-dir", default="output", help="输出目录 (默认: output)")
    split_col_parser.add_argument("--encoding", default="utf-8", help="文件编码 (默认: utf-8)")
    split_col_parser.add_argument("--sep", default=",", help="CSV分隔符 (默认: ,)")

    # ---- split-rows 子命令 ----
    split_rows_parser = subparsers.add_parser("split-rows", help="按行数拆分CSV文件")
    split_rows_parser.add_argument("-i", "--input", required=True, help="输入CSV文件")
    split_rows_parser.add_argument("-n", "--rows", type=int, required=True, help="每个文件的行数")
    split_rows_parser.add_argument("-o", "--output-dir", default="output", help="输出目录 (默认: output)")
    split_rows_parser.add_argument("--encoding", default="utf-8", help="文件编码 (默认: utf-8)")
    split_rows_parser.add_argument("--sep", default=",", help="CSV分隔符 (默认: ,)")

    # ---- info 子命令 ----
    info_parser = subparsers.add_parser("info", help="查看CSV文件信息")
    info_parser.add_argument("-i", "--input", required=True, help="输入CSV文件")
    info_parser.add_argument("--encoding", default="utf-8", help="文件编码 (默认: utf-8)")
    info_parser.add_argument("--sep", default=",", help="CSV分隔符 (默认: ,)")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "merge":
        merge_csv(args.input, args.output, encoding=args.encoding, sep=args.sep)
    elif args.command == "split-col":
        split_by_column(args.input, args.column, output_dir=args.output_dir, encoding=args.encoding, sep=args.sep)
    elif args.command == "split-rows":
        split_by_rows(args.input, args.rows, output_dir=args.output_dir, encoding=args.encoding, sep=args.sep)
    elif args.command == "info":
        info_csv(args.input, encoding=args.encoding, sep=args.sep)


if __name__ == "__main__":
    main()
