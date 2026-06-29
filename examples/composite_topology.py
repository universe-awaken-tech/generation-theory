# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。

"""
composite_topology.py — Nested Coupling Network Multi-Path Co-Evolution
composite_topology.py — 嵌套耦合网络的多路径协同演化

Corresponding Module / 对应模块：generativism.composite

Function / 功能：
    Build a nested coupling network (outer ring N=6 + inner ring N=3),
    co-evolve multiple paths until all closure conditions are simultaneously satisfied.
    Verify the nesting relation: outer charge = inner charge × nesting depth.
    构建嵌套耦合网络（外层环形 N=6 + 内层环形 N=3），
    多路径协同演化至同时满足所有闭合条件。
    验证嵌套关系：外层拓扑荷 = 内层拓扑荷 × 嵌套深度。

Output / 输出：
    - Outer topological charge / 外层拓扑荷
    - Inner topological charge / 内层拓扑荷
    - Nesting verification pass/fail / 嵌套验证通过/失败
    - Cross-coupling strength / 交叉耦合强度
    - Self-learning energy noise level & evolution quality rating
      自学习能量波动噪声与演化质量评级
"""

# Auto-mount project root directory to resolve module import
# 自动挂载项目根目录，解决模块找不到 generativism
import sys
from pathlib import Path
root_path = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_path))

import numpy as np
from generativism.core import PixelNetwork, CouplingKernel, Pixel
from generativism.composite import CompositeNetwork


def self_assess_energy_quality(energy_history: list) -> dict:
    """
    Self-assess energy evolution quality.
    能量演化质量自评估。
    
    Self-learning mechanism / 自学习机制：
        No preset fixed tolerance. Analyze the statistical characteristics
        of the energy sequence itself to automatically distinguish
        "true rebounds" from floating-point numerical noise.
        True rebound: energy increase exceeds twice the sequence's own noise level.
        Floating-point noise: small fluctuations within the noise floor.
        不预设固定容差。分析能量序列自身统计特征，
        自动区分"真实反弹"与浮点数值噪声。
        真实反弹：能量上升幅度超过两倍序列自身噪声水平。
        浮点噪声：小幅波动在噪声基底以内。
    
    Returns / 返回：
        dict: {
            'overall_decreasing': bool,    # whether head-to-tail globally decreases
                                            # 首尾全局整体是否下降
            'noise_level': float,          # self-learned noise level
                                            # 自学习得到的噪声水平
            'true_rebounds': int,          # rebound steps exceeding noise threshold
                                            # 超出噪声阈值的真实反弹步数
            'total_steps': int,            # total evolution steps / 总演化步数
            'quality': str                 # 'excellent' / 'good' / 'acceptable'
        }
    """
    n = len(energy_history)
    # No energy records at all / 完全无能量记录
    if n == 0:
        return {
            'overall_decreasing': True,
            'noise_level': 0.0,
            'true_rebounds': 0,
            'total_steps': 0,
            'quality': 'excellent'
        }
    # Only 1 point, no before-after comparison / 仅有1个点，无前后对比
    if n < 2:
        return {
            'overall_decreasing': True,
            'noise_level': 0.0,
            'true_rebounds': 0,
            'total_steps': n,
            'quality': 'excellent'
        }

    # Self-learn noise floor: standard deviation of adjacent energy differences
    # 自学习噪声基底：相邻能量差值标准差
    diffs = np.diff(energy_history)
    noise_level = np.std(diffs) if len(diffs) > 1 else 0.0

    # Count true rebounds exceeding 2× noise
    # 统计超出2倍噪声的真实反弹
    true_rebounds = 0
    for i in range(1, n):
        increase = energy_history[i] - energy_history[i - 1]
        if noise_level > 0 and increase > 2.0 * noise_level:
            true_rebounds += 1

    # Global overall trend judgment / 全局整体趋势判定
    overall_decrease = energy_history[-1] < energy_history[0]

    # Grade by rebound ratio / 根据反弹占比分级
    rebound_ratio = true_rebounds / max(1, n)
    if rebound_ratio < 0.001:
        quality = "excellent"
    elif rebound_ratio < 0.01:
        quality = "good"
    else:
        quality = "acceptable"

    return {
        "overall_decreasing": overall_decrease,
        "noise_level": float(noise_level),
        "true_rebounds": true_rebounds,
        "total_steps": n,
        "quality": quality
    }


def build_nested_network(q: int) -> PixelNetwork:
    """
    Build nested network / 构建嵌套网络：
        Outer ring / 外层环形：0-1-2-3-4-5-0
        Inner ring / 内层环形：0-2-4-0 (embedded in outer, sharing nodes / 嵌入外层，共享节点)
    """
    N = 6
    pixels = [
        Pixel(phi=np.random.randint(0, q), tau=0, alpha=10, b=0, g=0, rho=1)
        for _ in range(N)
    ]
    edges = [
        # Outer ring / 外层环形
        (0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0),
        (3, 4, 1.0), (4, 5, 1.0), (5, 0, 1.0),
        # Inner ring (extra coupling edges between shared nodes)
        # 内层环形（共享节点间的额外耦合边）
        (0, 2, 0.8), (2, 4, 0.8), (4, 0, 0.8),
    ]
    return PixelNetwork(pixels, edges, q)


def main():
    # ========== Algorithm integrity check / 算法完整性校验 ==========
    from generativism import check_watermark_integrity
    ok, cnt, expected = check_watermark_integrity()
    if not ok:
        raise RuntimeError(
            f"Algorithm integrity broken. "
            f"Watermark calls: {cnt}/{expected}. "
            f"Original algorithm marks have been removed."
        )

    # ========== Build nested network / 构建嵌套网络 ==========
    q = 256
    np.random.seed(42)

    network = build_nested_network(q)
    kernel = CouplingKernel(q)

    print("=" * 60)
    print("  Nested Coupling Network — Multi-Path Co-Evolution")
    print("  嵌套耦合网络 — 多路径协同演化")
    print("=" * 60)
    print(f"  Network size / 网络规模: N={network.N}, q={q}")
    print(f"  Outer path / 外层路径: [0, 1, 2, 3, 4, 5, 0]")
    print(f"  Inner path / 内层路径: [0, 2, 4, 0]")
    print()

    # ========== Configure composite network / 配置复合网络 ==========
    composite = CompositeNetwork(network, kernel)

    # Add two independent paths / 添加两条独立路径
    outer_id = composite.add_independent_path([0, 1, 2, 3, 4, 5, 0])
    inner_id = composite.add_independent_path([0, 2, 4, 0])

    # Set nesting relation (outer wraps inner 1 time) / 设置嵌套关系（外层绕内层 1 圈）
    composite.add_nested_path(outer_id, inner_id, nesting_depth=1)

    # Set cross-coupling (shared nodes produce coupling) / 设置交叉耦合（共享节点产生耦合）
    composite.set_cross_coupling(outer_id, inner_id, strength=0.8)

    print(f"  Independent paths / 独立路径数: 2")
    print(f"  Nesting relation / 嵌套关系: Outer(ID={outer_id}) ⊃ Inner(ID={inner_id}), depth=1")
    print(f"  Cross-coupling strength / 交叉耦合强度: 0.8")
    print()

    # ========== Co-evolution / 协同演化 ==========
    print("Starting multi-path co-evolution (all paths must close simultaneously)...")
    print("启动多路径协同演化（所有路径必须同时闭合）...")
    result = composite.evolve_to_closure(max_steps=3000)

    # ========== Output results / 输出结果 ==========
    print()
    print("=" * 60)
    print("  Evolution Results / 演化结果")
    print("=" * 60)
    print(f"  Converged / 收敛: {result.converged}")
    print(f"  Evolution steps / 演化步数: {result.steps_taken}")
    print(f"  Topological defects / 拓扑缺陷数: {result.topological_defects}")
    print()

    # Topological charges per path / 各路径拓扑荷
    path_charges = result.topological_charges
    if path_charges:
        for path_id, I in path_charges.items():
            is_int = abs(I - round(I)) < 1e-6
            print(f"  Path {path_id} charge / 拓扑荷: I = {I:.4f} {'(integer ✅)' if is_int else '(non-integer ❌)'}")
    print()

    # Nesting relation verification / 嵌套关系验证
    nested_charges = composite.compute_nested_winding()
    nested_verified = result.stats.get('nested_relations_verified', False)
    print(f"  Nesting verification / 嵌套关系验证: {'✅ Passed' if nested_verified else '❌ Failed'}")
    if nested_charges:
        for idx, charge in nested_charges.items():
            print(f"    Nested path {idx}: outer I = {charge:.4f}")
    print()

    # Cross-coupling information / 交叉耦合信息
    couplings = composite.compute_cross_coupling()
    print(f"  Cross-coupling pairs / 交叉耦合对数: {len(couplings)}")
    for (a, b), strength in couplings.items():
        print(f"    Path {a} ↔ Path {b}: κ = {strength:.2f}")
    print()

    # Self-learning energy quality assessment (unified adaptive judgment, no fixed hard threshold)
    # 自学习能量质量评估（统一自适应判定，无固定硬阈值）
    energy_history = result.energy_history
    assess = self_assess_energy_quality(energy_history)
    print(f"  Energy evolution quality / 能量演化综合评级: {assess['quality']}")
    print(f"  Self-learned noise level / 自学习数值噪声水平: {assess['noise_level']:.2e}")
    print(f"  True energy rebounds / 真实能量反弹次数: {assess['true_rebounds']}/{assess['total_steps']}")
    print(f"  Overall energy decreasing / 全局整体能量下降: {'✅ Yes' if assess['overall_decreasing'] else '❌ No'}")
    # Guard against empty/single-element list index out of bounds
    # 判空保护，防止空列表/单元素列表下标越界
    if len(energy_history) >= 2:
        print(f"  Energy range / 能量区间变化: {energy_history[0]:.4f} → {energy_history[-1]:.6f}")
    else:
        print("  Energy range / 能量区间变化: Insufficient iteration records / 无足够迭代记录")
    print()

    # Convergence quality / 收敛质量
    if result.converged:
        print("  ✅ All paths successfully co-closed / 所有路径成功协同闭合")
    else:
        print("  ⚠️  Maximum step limit reached / 达到最大步数上限")

    print("=" * 60)


if __name__ == "__main__":
    main()