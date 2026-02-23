#!/usr/bin/env python3
"""按文件时间将文件整理到 年/月 目录中。

示例:
    python organize_files_by_date.py "D:/Downloads" --time-field modified --dry-run
"""

from __future__ import annotations

import argparse
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class MovePlan:
    source: Path
    target: Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="按文件时间将文件整理为 根目录/年/月/文件"
    )
    parser.add_argument(
        "root",
        type=Path,
        help="要整理的根目录，例如 D:/Downloads",
    )
    parser.add_argument(
        "--time-field",
        choices=("created", "modified"),
        default="modified",
        help="使用创建时间(created)或修改时间(modified)来归档，默认 modified",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅打印将要执行的操作，不实际移动文件",
    )
    return parser.parse_args()


def iter_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if path.is_file():
            yield path


def get_file_time(path: Path, time_field: str) -> datetime:
    stat = path.stat()
    timestamp = stat.st_ctime if time_field == "created" else stat.st_mtime
    return datetime.fromtimestamp(timestamp)


def build_move_plans(root: Path, time_field: str) -> list[MovePlan]:
    plans: list[MovePlan] = []
    for source in iter_files(root):
        dt = get_file_time(source, time_field)
        year = f"{dt.year:04d}"
        month = f"{dt.month:02d}"
        target = root / year / month / source.name

        # 若已在目标路径，无需移动
        if source.resolve() == target.resolve():
            continue

        # 处理重名文件，自动追加序号
        if target.exists():
            stem, suffix = target.stem, target.suffix
            index = 1
            while True:
                candidate = target.with_name(f"{stem}_{index}{suffix}")
                if not candidate.exists():
                    target = candidate
                    break
                index += 1

        plans.append(MovePlan(source=source, target=target))

    # 按时间排序后移动（非必须，但输出更直观）
    plans.sort(key=lambda p: get_file_time(p.source, time_field))
    return plans


def execute_plans(plans: list[MovePlan], dry_run: bool) -> None:
    if not plans:
        print("没有需要移动的文件。")
        return

    for plan in plans:
        print(f"{'[DRY-RUN] ' if dry_run else ''}{plan.source} -> {plan.target}")
        if dry_run:
            continue

        plan.target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(plan.source), str(plan.target))

    if dry_run:
        print(f"\n预览完成，共 {len(plans)} 个文件。")
    else:
        print(f"\n整理完成，共移动 {len(plans)} 个文件。")


def main() -> None:
    args = parse_args()
    root: Path = args.root.expanduser().resolve()

    if not root.exists() or not root.is_dir():
        raise SystemExit(f"目录不存在或不是文件夹: {root}")

    plans = build_move_plans(root=root, time_field=args.time_field)
    execute_plans(plans=plans, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
