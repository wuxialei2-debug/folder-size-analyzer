#!/usr/bin/env python3
import os
import sys
import argparse

def get_size(path):
    total = 0
    try:
        with os.scandir(path) as it:
            for entry in it:
                if entry.is_file(follow_symlinks=False):
                    total += entry.stat().st_size
                elif entry.is_dir(follow_symlinks=False):
                    total += get_size(entry.path)
    except (PermissionError, OSError):
        pass
    return total

def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"

def main():
    parser = argparse.ArgumentParser(description='统计指定目录下直接子文件夹的大小')
    parser.add_argument('path', nargs='?', default='.', help='要扫描的目录路径（默认为当前目录）')
    parser.add_argument('-d', '--detail', action='store_true', help='递归显示每个子文件夹下的更深层子文件夹大小')
    parser.add_argument('-n', '--top', type=int, default=None, help='只显示前 n 个最大的项目')
    args = parser.parse_args()

    target_path = os.path.abspath(args.path)
    if not os.path.isdir(target_path):
        print(f"错误：'{target_path}' 不是有效目录")
        sys.exit(1)

    print(f"正在扫描: {target_path}")
    items = []
    try:
        with os.scandir(target_path) as it:
            for entry in it:
                if entry.is_dir(follow_symlinks=False):
                    print(f"  计算 {entry.name} 的大小...", end='', flush=True)
                    size = get_size(entry.path)
                    print(f" {format_size(size)}")
                    items.append((entry.name, size, entry.path))
    except PermissionError:
        print("警告：权限不足，无法读取部分目录")

    if not items:
        print("未找到子文件夹。")
        return

    items.sort(key=lambda x: x[1], reverse=True)

    if args.top:
        items = items[:args.top]

    print("\n===== 子文件夹大小统计（从大到小）=====")
    for name, size, full_path in items:
        print(f"{format_size(size):>10}  {name}")

    if args.detail:
        print("\n===== 详细信息（递归子文件夹）=====")
        for name, size, full_path in items:
            print(f"\n{name} ({format_size(size)}):")
            sub_items = []
            try:
                with os.scandir(full_path) as it2:
                    for entry2 in it2:
                        if entry2.is_dir(follow_symlinks=False):
                            sub_size = get_size(entry2.path)
                            sub_items.append((entry2.name, sub_size))
                sub_items.sort(key=lambda x: x[1], reverse=True)
                for sub_name, sub_size in sub_items:
                    print(f"    {format_size(sub_size):>8}  {sub_name}")
                if not sub_items:
                    print("    (无更深层子文件夹)")
            except PermissionError:
                print("    (权限不足)")

    total = sum(s for _, s, _ in items)
    print(f"\n总大小: {format_size(total)}")

if __name__ == '__main__':
    main()
