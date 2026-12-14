#!/usr/bin/env python3
"""All-subject offline interactive 2D/3D visualizer catalog and safe exporter.

Uses only the Python standard library. Every shipped HTML visualizer is
self-contained, zero-CDN, dual-theme (host CSS vars + light/dark fallback),
and strictly UTF-8 LF.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


class VisualizerError(ValueError):
    """Raised on unknown topic, unsafe path, or broken visualizer asset."""


VISUALIZER_CATALOG: tuple[dict[str, Any], ...] = (
    # 408 Data Structures (13)
    {"id": "ds-mst", "subject": "ds", "dimension": "2d", "title": "最小生成树（Kruskal / Prim）", "filename": "ds-mst.html", "kpIds": ["DS-GRAPH-002"], "tabs": ["克鲁斯卡尔 (Kruskal)", "普里姆 (Prim)"]},
    {"id": "ds-aov-aoe", "subject": "ds", "dimension": "2d", "title": "AOV 拓扑排序与 AOE 关键路径", "filename": "ds-aov-aoe.html", "kpIds": ["DS-GRAPH-004"], "tabs": ["AOV 拓扑排序", "AOE 关键路径"]},
    {"id": "ds-dijkstra", "subject": "ds", "dimension": "2d", "title": "Dijkstra 最短路径与负权边反例", "filename": "ds-dijkstra.html", "kpIds": ["DS-GRAPH-003"], "tabs": ["Dijkstra 单步演示", "负权边失效反例"]},
    {"id": "ds-trees", "subject": "ds", "dimension": "2d", "title": "BST 删除、AVL 旋转与 B-树分裂删除", "filename": "ds-trees.html", "kpIds": ["DS-SEARCH-002", "DS-TREE-002"], "tabs": ["BST 删除", "AVL 旋转", "B树分裂", "B树删除"]},
    {"id": "ds-bplus-tree", "subject": "ds", "dimension": "2d", "title": "3 阶 B+ 树结构与随机/范围查找", "filename": "ds-bplus-tree.html", "kpIds": ["DS-SEARCH-002"], "tabs": ["结构总览", "随机查 30", "范围查 [15,35]"]},
    {"id": "ds-hash-collision", "subject": "ds", "dimension": "2d", "title": "散列表冲突解决（线性/二次探测与拉链法）", "filename": "ds-hash-collision.html", "kpIds": ["DS-SEARCH-003"], "tabs": ["线性探测", "二次探测", "拉链法"]},
    {"id": "ds-hash-asl", "subject": "ds", "dimension": "2d", "title": "散列表 ASL 成功/失败、逻辑删除与公共溢出区", "filename": "ds-hash-asl.html", "kpIds": ["DS-SEARCH-003"], "tabs": ["ASL 成功", "ASL 失败", "逻辑删除", "公共溢出区"]},
    {"id": "ds-sort-insertion", "subject": "ds", "dimension": "2d", "title": "插入类排序（直接/折半/希尔）", "filename": "ds-sort-insertion.html", "kpIds": ["DS-SORT-001"], "tabs": ["直接插入", "折半插入", "希尔排序"]},
    {"id": "ds-sort-exchange", "subject": "ds", "dimension": "2d", "title": "交换类排序（冒泡与快排 Partition）", "filename": "ds-sort-exchange.html", "kpIds": ["DS-SORT-001"], "tabs": ["冒泡排序", "快速排序 (Partition)"]},
    {"id": "ds-sort-selection", "subject": "ds", "dimension": "2d", "title": "选择类排序（简单选择与大根堆排序）", "filename": "ds-sort-selection.html", "kpIds": ["DS-SORT-001"], "tabs": ["简单选择", "建大根堆", "堆排输出"]},
    {"id": "ds-sort-merge", "subject": "ds", "dimension": "2d", "title": "归并类排序（二路归并趟数与 Merge 稳定性）", "filename": "ds-sort-merge.html", "kpIds": ["DS-SORT-001"], "tabs": ["二路归并全过程", "Merge 合并与稳定性"]},
    {"id": "ds-sort-radix", "subject": "ds", "dimension": "2d", "title": "基数类排序（LSD 最低位优先链式桶）", "filename": "ds-sort-radix.html", "kpIds": ["DS-SORT-001"], "tabs": ["LSD 基数排序"]},
    {"id": "ds-sort-external", "subject": "ds", "dimension": "2d", "title": "外部排序（败者树、置换-选择与最佳归并树）", "filename": "ds-sort-external.html", "kpIds": ["DS-SORT-001"], "tabs": ["败者树 (k=4)", "置换-选择", "最佳归并树"]},
    # 408 Computer Organization (3)
    {"id": "co-ieee754", "subject": "co", "dimension": "2d", "title": "变形补码双符号位判溢与 IEEE 754 单精度拆解", "filename": "co-ieee754.html", "kpIds": ["CO-DATA-001", "CO-DATA-002"], "tabs": ["IEEE 754 (-13.25)", "双符号位判溢"]},
    {"id": "co-cache-mapping", "subject": "co", "dimension": "2d", "title": "Cache 地址拆分与三种映射对比", "filename": "co-cache-mapping.html", "kpIds": ["CO-CACHE-001", "CO-CACHE-002"], "tabs": ["直接映射", "全相联", "2 路组相联"]},
    {"id": "co-pipeline", "subject": "co", "dimension": "2d", "title": "五级指令流水线时空图与旁路转发", "filename": "co-pipeline.html", "kpIds": ["CO-PIPE-001"], "tabs": ["理想流水", "RAW 停顿气泡", "旁路转发 Forwarding"]},
    # 408 Operating Systems (4)
    {"id": "os-cpu-scheduling", "subject": "os", "dimension": "2d", "title": "CPU 进程调度甘特图对比（FCFS/SJF/RR）", "filename": "os-cpu-scheduling.html", "kpIds": ["OS-SCHED-001", "OS-SCHED-002"], "tabs": ["FCFS 先来先服务", "非抢占 SJF", "时间片轮转 RR(q=2)"]},
    {"id": "os-banker", "subject": "os", "dimension": "2d", "title": "银行家算法安全性检查", "filename": "os-banker.html", "kpIds": ["OS-DEAD-001"], "tabs": ["安全性检查"]},
    {"id": "os-page-replacement", "subject": "os", "dimension": "2d", "title": "请求分页页面置换对比（FIFO/LRU/OPT）", "filename": "os-page-replacement.html", "kpIds": ["OS-MEM-004"], "tabs": ["FIFO 先进先出", "LRU 最近最久未用", "OPT 最佳置换"]},
    {"id": "os-disk-scheduling", "subject": "os", "dimension": "2d", "title": "磁盘移臂调度折线图（FCFS/SSTF/SCAN/C-SCAN）", "filename": "os-disk-scheduling.html", "kpIds": ["OS-DISK-001"], "tabs": ["FCFS", "SSTF 最短寻道", "SCAN 电梯", "C-SCAN 循环"]},
    # 408 Computer Networks (3)
    {"id": "cn-subnet-cidr", "subject": "cn", "dimension": "2d", "title": "IPv4 子网划分与 CIDR 最长前缀匹配", "filename": "cn-subnet-cidr.html", "kpIds": ["CN-NET-001", "CN-NET-002"], "tabs": ["子网划分 (/24 -> /26)", "CIDR 最长前缀匹配"]},
    {"id": "cn-tcp-handshake", "subject": "cn", "dimension": "2d", "title": "TCP 三次握手与四次挥手状态机", "filename": "cn-tcp-handshake.html", "kpIds": ["CN-TCP-001"], "tabs": ["三次握手（建立连接）", "四次挥手（释放连接）"]},
    {"id": "cn-tcp-congestion", "subject": "cn", "dimension": "2d", "title": "TCP 拥塞控制 cwnd 演进曲线", "filename": "cn-tcp-congestion.html", "kpIds": ["CN-TCP-002"], "tabs": ["cwnd 演进"]},
    # Math I / II (4 2D + 3 3D)
    {"id": "math-calculus-extrema", "subject": "math", "dimension": "2d", "title": "函数单调性、极值与凹凸拐点三线联动", "filename": "math-calculus-extrema.html", "kpIds": [], "tabs": ["三线联动"]},
    {"id": "math-double-integral", "subject": "math", "dimension": "2d", "title": "二重积分交换积分次序与极坐标区域", "filename": "math-double-integral.html", "kpIds": [], "tabs": ["X 型", "Y 型", "极坐标"]},
    {"id": "math-linear-transform", "subject": "math", "dimension": "2d", "title": "矩阵初等行变换与线性方程组解的判定", "filename": "math-linear-transform.html", "kpIds": [], "tabs": ["唯一解", "无穷解", "无解"]},
    {"id": "math-prob-normal", "subject": "math", "dimension": "2d", "title": "正态分布 3σ 原则与常见抽样分布（数一）", "filename": "math-prob-normal.html", "kpIds": [], "tabs": ["±1σ", "±2σ", "±3σ"]},
    {"id": "math-3d-surfaces", "subject": "math", "dimension": "3d", "title": "空间二次曲面与切平面法向量（3D 可拖拽）", "filename": "math-3d-surfaces.html", "kpIds": [], "tabs": ["椭圆抛物面", "马鞍面", "圆锥面", "椭球/球面"]},
    {"id": "math-3d-triple-integral", "subject": "math", "dimension": "3d", "title": "三重积分立体区域与动态切片（3D 可拖拽）", "filename": "math-3d-triple-integral.html", "kpIds": [], "tabs": ["先二后一（水平切片）", "先一后二（穿线投影）", "球面坐标"]},
    {"id": "math-3d-vector-space", "subject": "math", "dimension": "3d", "title": "三元线性方程组三平面交集（3D 可拖拽）", "filename": "math-3d-vector-space.html", "kpIds": [], "tabs": ["唯一解", "无穷解", "无解"]},
    # English I / II (2)
    {"id": "en-long-sentence", "subject": "english", "dimension": "2d", "title": "考研英语长难句三步分层拆解", "filename": "en-long-sentence.html", "kpIds": [], "tabs": ["三步拆解"]},
    {"id": "en-reading-logic", "subject": "english", "dimension": "2d", "title": "考研英语阅读定位与干扰项排除路径", "filename": "en-reading-logic.html", "kpIds": [], "tabs": ["选项 A", "选项 B", "选项 C", "选项 D"]},
    # Politics (2)
    {"id": "pol-timeline-history", "subject": "politics", "dimension": "2d", "title": "中国近现代史纲要核心会议时间轴", "filename": "pol-timeline-history.html", "kpIds": [], "tabs": ["会议时间轴"]},
    {"id": "pol-marx-framework", "subject": "politics", "dimension": "2d", "title": "马克思主义基本原理核心框架联动图", "filename": "pol-marx-framework.html", "kpIds": [], "tabs": ["唯物论", "辩证法三大规律", "认识论", "政经核心公式"]},
)

CATALOG_BY_ID: dict[str, dict[str, Any]] = {item["id"]: item for item in VISUALIZER_CATALOG}
FORBIDDEN_RE = re.compile(
    r"\b(?:" + "bai" + "du" + "|" + "net" + "disk" + "|" + "local" + "storage" + "|" + "study" + "-state)\b",
    re.IGNORECASE,
)
EXTERNAL_URL_RE = re.compile(r"https?://", re.IGNORECASE)


def _check_no_symlink(path: Path) -> None:
    cur = path
    for part in (cur, *cur.parents):
        if part.is_symlink():
            raise VisualizerError(f"refusing to traverse or write through symlink: {part}")


def locate_assets_dir(base_file: Path | None = None) -> Path:
    anchor = (base_file or Path(__file__)).resolve()
    candidates = [
        anchor.parents[1] / "assets" / "visualizers",
        anchor.parents[2] / "plugins" / "kaoyan-408" / "assets" / "visualizers",
        anchor.parents[2] / "src" / "shared" / "assets" / "visualizers",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    raise VisualizerError("visualizer assets directory not found")


def list_visualizers(
    *,
    subject: str | None = None,
    dimension: str | None = None,
    kp: str | None = None,
) -> list[dict[str, Any]]:
    items = list(VISUALIZER_CATALOG)
    if subject:
        subj = subject.strip().lower()
        items = [item for item in items if item["subject"] == subj]
    if dimension:
        dim = dimension.strip().lower()
        items = [item for item in items if item["dimension"] == dim]
    if kp:
        kp_norm = kp.strip().upper()
        items = [item for item in items if kp_norm in item["kpIds"]]
    return items


def export_visualizer(topic_id: str, out_path: Path, *, assets_dir: Path | None = None) -> dict[str, Any]:
    if topic_id not in CATALOG_BY_ID:
        raise VisualizerError(f"unknown visualizer topic: {topic_id!r}")
    entry = CATALOG_BY_ID[topic_id]
    src_dir = (assets_dir or locate_assets_dir()).resolve()
    src_path = src_dir / entry["filename"]
    _check_no_symlink(src_path)
    if not src_path.is_file():
        raise VisualizerError(f"visualizer asset missing: {src_path}")
    raw = src_path.read_bytes()
    if b"\r" in raw or b"\x00" in raw:
        raise VisualizerError(f"visualizer asset must be UTF-8 LF without NUL: {src_path}")
    text = raw.decode("utf-8")

    dst = Path(out_path)
    _check_no_symlink(dst)
    resolved_dst = dst.resolve()
    if resolved_dst == src_path.resolve() or src_dir in resolved_dst.parents:
        raise VisualizerError("refusing to overwrite canonical visualizer assets directory")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8", newline="\n")
    written = dst.read_bytes()
    return {
        "topic": entry["id"],
        "subject": entry["subject"],
        "dimension": entry["dimension"],
        "title": entry["title"],
        "output": str(dst),
        "bytes": len(written),
        "sha256": hashlib.sha256(written).hexdigest(),
    }


def verify_all(*, assets_dir: Path | None = None) -> dict[str, Any]:
    src_dir = (assets_dir or locate_assets_dir()).resolve()
    checked = 0
    errors: list[str] = []
    for entry in VISUALIZER_CATALOG:
        path = src_dir / entry["filename"]
        if not path.is_file() or path.is_symlink():
            errors.append(f"missing or symlink: {entry['filename']}")
            continue
        raw = path.read_bytes()
        if b"\r" in raw or b"\x00" in raw:
            errors.append(f"non-LF or NUL byte: {entry['filename']}")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"invalid UTF-8: {entry['filename']}")
            continue
        cleaned = text.replace("http://www.w3.org/2000/svg", "")
        if EXTERNAL_URL_RE.search(cleaned):
            errors.append(f"external URL found: {entry['filename']}")
        if FORBIDDEN_RE.search(text):
            errors.append(f"forbidden marker found: {entry['filename']}")
        if entry["dimension"] == "3d":
            if "<canvas" not in text or "pointerdown" not in text:
                errors.append(f"3D visualizer missing canvas or drag handler: {entry['filename']}")
        checked += 1
    return {
        "valid": not errors and checked == len(VISUALIZER_CATALOG),
        "checked": checked,
        "expected": len(VISUALIZER_CATALOG),
        "errors": errors,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List available offline visualizers")
    p_list.add_argument("--subject", choices=("ds", "co", "os", "cn", "math", "english", "politics"))
    p_list.add_argument("--dimension", choices=("2d", "3d"))
    p_list.add_argument("--kp", help="Filter by 408 knowledge point ID, e.g. DS-SORT-001")

    p_exp = sub.add_parser("export", help="Export one self-contained offline HTML visualizer")
    p_exp.add_argument("--topic", required=True, help="Visualizer topic ID")
    p_exp.add_argument("--out", type=Path, required=True, help="Destination .html path")

    sub.add_parser("verify", help="Verify all offline visualizer assets")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    try:
        if args.command == "list":
            payload = list_visualizers(subject=args.subject, dimension=args.dimension, kp=args.kp)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        if args.command == "export":
            payload = export_visualizer(args.topic, args.out)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        if args.command == "verify":
            payload = verify_all()
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0 if payload["valid"] else 1
    except VisualizerError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
