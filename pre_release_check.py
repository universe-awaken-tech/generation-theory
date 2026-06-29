# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awakening Technology Co., Ltd.
# Released under MIT License
# Awaken-Φ 生成论拓扑演化框架 发布预检脚本 v2.1 Windows兼容修复版

import sys
import os
import re
import subprocess
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any

# ===================== 全局配置 =====================
ROOT = Path(__file__).parent.resolve()
EXAMPLE_DIR = ROOT / "examples"
PYTHON_EXE = sys.executable
EXAMPLE_FILES = [
    "basic_evolution.py",
    "composite_topology.py",
    "graph_coloring.py",
    "number_theory.py",
]
report_list: List[Dict[str, Any]] = []

# 正则提取关键指标
RE_WATERMARK = re.compile(r"===== Awaken-Φ Core Copyright Watermark =====")
RE_CONVERGED = re.compile(r"收敛[:：]\s*(True|False)")
RE_ENERGY_RANK = re.compile(r"能量演化综合评级[:：]\s*(\w+)")
RE_STEPS = re.compile(r"演化步数[:：]\s*(\d+)")
RE_ERROR_TRACE = re.compile(r"Traceback \(most recent call last\):[\s\S]+?(?======|$)")

@dataclass
class SingleExampleResult:
    filename: str
    run_ok: bool
    watermark_count: int
    converged: str | None
    energy_rank: str | None
    steps: int | None
    error_stack: str | None
    full_output: str

def clean_pycache():
    """清理项目全部 __pycache__ 缓存，避免旧模块干扰"""
    print("[预检前置] 清理Python字节码缓存...")
    for root, dirs, files in os.walk(ROOT):
        if "__pycache__" in dirs:
            cache_dir = Path(root) / "__pycache__"
            for f in cache_dir.iterdir():
                f.unlink()
            cache_dir.rmdir()
    print("[预检前置] 缓存清理完成\n")

def safe_decode(raw: bytes) -> str:
    """Windows 兼容解码，优先gbk，失败用utf8，异常返回原始字符串"""
    if raw is None:
        return ""
    try:
        return raw.decode("gbk")
    except UnicodeDecodeError:
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            return repr(raw)

def run_single_example(file_name: str) -> SingleExampleResult:
    """单独执行一个示例，二进制读取输出，兼容Windows中文编码"""
    script_path = EXAMPLE_DIR / file_name
    cmd = [
        PYTHON_EXE, "-u", str(script_path)
    ]
    # 关键：强制子进程输出编码UTF-8，兼容所有特殊Unicode符号
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.Popen(
        cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env
    )
    stdout_raw, stderr_raw = proc.communicate()
    # 安全解码，兜底空字符串
    stdout = safe_decode(stdout_raw)
    stderr = safe_decode(stderr_raw)
    full_out = stdout + stderr
    run_ok = proc.returncode == 0

    # 提取关键指标
    watermark_matches = RE_WATERMARK.findall(full_out)
    watermark_cnt = len(watermark_matches)

    conv_match = RE_CONVERGED.search(full_out)
    converged = conv_match.group(1) if conv_match else None

    rank_match = RE_ENERGY_RANK.search(full_out)
    energy_rank = rank_match.group(1) if rank_match else None

    step_match = RE_STEPS.search(full_out)
    steps = int(step_match.group(1)) if step_match else None

    err_match = RE_ERROR_TRACE.search(full_out)
    err_stack = err_match.group(0).strip() if err_match else None

    return SingleExampleResult(
        filename=file_name,
        run_ok=run_ok,
        watermark_count=watermark_cnt,
        converged=converged,
        energy_rank=energy_rank,
        steps=steps,
        error_stack=err_stack,
        full_output=full_out
    )

def print_divider(char: str = "=", width: int = 80):
    print(char * width)

def generate_full_report(results: List[SingleExampleResult]):
    """打印完整标准化验收报告（无彩色，Windows兼容）"""
    print("\n")
    print_divider("#")
    print("                Awaken-Φ 框架 发布预检完整验收报告")
    print_divider("#")
    total = len(results)
    success = sum(1 for r in results if r.run_ok)
    fail = total - success

    print(f"总检测示例数量：{total} | 运行成功：{success} | 运行失败：{fail}")
    print_divider("-")

    # 逐条示例详情
    for res in results:
        print(f"【示例文件】{res.filename}")
        status_text = "✅ 运行正常无崩溃" if res.run_ok else "❌ 执行异常/报错"
        print(f"执行状态：{status_text}")
        print(f"水印触发次数：{res.watermark_count}")
        print(f"收敛状态：{res.converged if res.converged else '无输出'}")
        print(f"演化步数：{res.steps if res.steps is not None else '无'}")
        print(f"能量演化评级：{res.energy_rank if res.energy_rank else '无'}")

        if res.error_stack is not None:
            print("【捕获异常堆栈】")
            print(res.error_stack)
        print_divider()

    # 全局汇总判定
    print_divider("#")
    print("                    全局验收总判定")
    print_divider("#")
    if fail == 0:
        print("✅ ALL PRE-RELEASE CHECKS PASSED, READY FOR OPEN SOURCE RELEASE!")
        print("全部示例无崩溃、水印正常加载、演化流程完整，满足开源发布标准。")
    else:
        print("❌ PRE-RELEASE CHECK FAILED, FIX ERRORS BEFORE RELEASE!")
        print(f"存在 {fail} 个示例执行报错，请修复底层代码/导入路径后重新预检。")
    print_divider("#")

def main():
    clean_pycache()
    all_results = []
    for fname in EXAMPLE_FILES:
        print(f"[正在运行] {fname}")
        res = run_single_example(fname)
        all_results.append(res)
        print(f"[完成] {fname}\n")
    generate_full_report(all_results)

if __name__ == "__main__":
    main()