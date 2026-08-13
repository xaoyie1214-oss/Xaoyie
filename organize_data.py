#!/usr/bin/env python3
"""整理 CSV 或 JSON 表格数据的命令行工具。"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any, Iterable


def normalize_header(value: str) -> str:
    """将字段名转换为便于处理的 snake_case。"""
    value = value.strip().lower()
    value = re.sub(r"[^\w]+", "_", value, flags=re.UNICODE)
    return value.strip("_") or "unnamed"


def clean_value(value: Any) -> Any:
    """清理字符串两端空白并合并中间的连续空白。"""
    if isinstance(value, str):
        return " ".join(value.split())
    return value


def make_unique_headers(headers: Iterable[str]) -> list[str]:
    """规范字段名，并为重复字段名添加数字后缀。"""
    result: list[str] = []
    counts: dict[str, int] = {}
    for header in headers:
        base = normalize_header(header)
        counts[base] = counts.get(base, 0) + 1
        suffix = f"_{counts[base]}" if counts[base] > 1 else ""
        result.append(f"{base}{suffix}")
    return result


def read_records(path: Path) -> list[dict[str, Any]]:
    """读取 CSV 文件或由对象数组组成的 JSON 文件。"""
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            try:
                headers = make_unique_headers(next(reader))
            except StopIteration:
                return []
            return [dict(zip(headers, row)) for row in reader]

    if path.suffix.lower() == ".json":
        with path.open(encoding="utf-8") as source:
            data = json.load(source)
        if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
            raise ValueError("JSON 顶层必须是对象数组")
        headers = make_unique_headers(
            dict.fromkeys(str(key) for row in data for key in row).keys()
        )
        key_map = dict(zip(
            dict.fromkeys(str(key) for row in data for key in row).keys(), headers
        ))
        return [{key_map[str(key)]: value for key, value in row.items()} for row in data]

    raise ValueError("仅支持 .csv 和 .json 输入文件")


def organize(
    records: Iterable[dict[str, Any]],
    *,
    dedupe_by: list[str] | None = None,
    sort_by: str | None = None,
    drop_empty: bool = False,
) -> list[dict[str, Any]]:
    """清理、去重并排序记录。"""
    cleaned = [
        {key: clean_value(value) for key, value in record.items()}
        for record in records
    ]
    if drop_empty:
        cleaned = [row for row in cleaned if any(value not in ("", None) for value in row.values())]

    fields = dedupe_by or []
    if fields:
        seen: set[tuple[Any, ...]] = set()
        unique: list[dict[str, Any]] = []
        for row in cleaned:
            marker = tuple(row.get(field) for field in fields)
            if marker not in seen:
                seen.add(marker)
                unique.append(row)
        cleaned = unique

    if sort_by:
        cleaned.sort(key=lambda row: (row.get(sort_by) in (None, ""), str(row.get(sort_by, "")).casefold()))
    return cleaned


def write_records(path: Path, records: list[dict[str, Any]]) -> None:
    """按照输出文件扩展名写入 CSV 或 JSON。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".json":
        with path.open("w", encoding="utf-8") as target:
            json.dump(records, target, ensure_ascii=False, indent=2)
            target.write("\n")
        return
    if path.suffix.lower() == ".csv":
        headers = list(dict.fromkeys(key for row in records for key in row))
        with path.open("w", encoding="utf-8-sig", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=headers)
            if headers:
                writer.writeheader()
                writer.writerows(records)
        return
    raise ValueError("输出文件扩展名必须是 .csv 或 .json")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="清理、去重、排序 CSV/JSON 表格数据")
    parser.add_argument("input", type=Path, help="输入的 .csv 或 .json 文件")
    parser.add_argument("output", type=Path, help="输出的 .csv 或 .json 文件")
    parser.add_argument("--dedupe-by", nargs="+", default=[], metavar="FIELD", help="按一个或多个字段去重")
    parser.add_argument("--sort-by", metavar="FIELD", help="按字段升序排列")
    parser.add_argument("--drop-empty", action="store_true", help="删除完全空白的记录")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        records = read_records(args.input)
        result = organize(
            records,
            dedupe_by=args.dedupe_by,
            sort_by=args.sort_by,
            drop_empty=args.drop_empty,
        )
        write_records(args.output, result)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"错误：{error}")
        return 1
    print(f"整理完成：{len(records)} 条输入，{len(result)} 条输出 -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
