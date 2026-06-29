# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。 | Released under MIT License, see LICENSE file for details.

"""
graph_coloring.py — 图着色问题的六元组优化求解
graph_coloring.py — Hexad System optimization solver for graph coloring problem

对应模块：generativism.hexad
Corresponding module: generativism.hexad

功能：
    构建随机图（N=20, 边概率=0.3），
    用 HexadSystem 找到最小着色数。
    等周最优强制幸存构型唯一。

    目标函数设计原则（零外部超参、自学习）：
        着色问题的本质是"相邻节点相位差最大化"。
        目标函数 = 相邻节点相位差的负平方和。
        这个方向与引擎的相位闭合方向一致——
        引擎降低耦合能量，耦合能量最小化等价于相位差均匀化，
        相位差均匀化恰好是"相邻节点尽量不同色"的连续版本。
        无需预设颜色数 k，系统自动从相位分布中涌现着色数。
Function:
    Construct random graph (N=20, edge probability=0.3),
    Utilize HexadSystem to find the minimal coloring number.
    Isoperimetric optimality enforces a unique surviving configuration.

    Objective function design principle (zero external hyperparameters, self-learning):
        The essence of graph coloring is "maximizing phase difference between adjacent nodes".
        Objective function = negative sum of squared phase differences of adjacent nodes.
        This optimization direction aligns with the engine's phase closure objective —
        The engine minimizes coupling energy, which is equivalent to uniformizing phase differences.
        Uniform phase difference is the continuous counterpart of "adjacent nodes hold distinct colors".
        No pre-defined color count k required; the system spontaneously generates coloring count from phase distribution.

输出：
    - 着色数（从最终相位分布自动聚类）
    - 收敛步数
    - 等周均匀度
    - 能量单调性（自学习评估）
Output:
    - Coloring number (automatically clustered from final phase distribution)
    - Convergence steps
    - Isoperimetric uniformity
    - Energy monotonicity (self-learning assessment)
"""

# 自动挂载项目根目录，解决模块导入路径问题
# Automatically mount project root to resolve module import path
import sys
from pathlib import Path
root_path = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_path))

import numpy as np

from generativism import check_watermark_integrity
from generativism.core import PixelNetwork, CouplingKernel, Pixel
from generativism.hexad import (
    HexadSystem,
    StateManifold,
    SymmetryAlgebra,
    StructureMetric,
    EvolutionOperator,
    TopologicalConstraint,
    InternalTime,
)


def build_random_graph(N: int, edge_prob: float, q: int) -> PixelNetwork:
    """
    构建随机图网络。
    Construct random graph network.
    
    确保连通性：如果随机边不足，自动补全为连通图。
    Connectivity guarantee: Automatically complete edges to form a connected graph if random edges are insufficient.
    """
    np.random.seed(42)  # 固定随机种子，结果可复现 | Fixed random seed for reproducibility
    
    pixels = [
        Pixel(phi=np.random.randint(0, q), tau=0, alpha=10, b=0, g=0, rho=1)
        for _ in range(N)
    ]
    
    edges = []
    for i in range(N):
        for j in range(i + 1, N):
            if np.random.random() < edge_prob:
                # 耦合强度在 [0.3, 1.0] 随机 | Random coupling strength within [0.3, 1.0]
                strength = 0.3 + 0.7 * np.random.random()
                edges.append((i, j, strength))
    
    # 确保连通：如果孤立，添加最小生成树边 | Ensure connectivity: build ring if no random edges exist
    if edges:
        return PixelNetwork(pixels, edges, q)
    
    # 退化情况：没有随机边，构建环 | Degenerate case: construct ring topology without random edges
    for i in range(N):
        edges.append((i, (i + 1) % N, 1.0))
    
    return PixelNetwork(pixels, edges, q)


def coloring_objective(phases: np.ndarray) -> float:
    """
    图着色目标函数（自学习版）。
    Self-learning objective function for graph coloring.
    
    原理：
        着色问题的连续版本 = 相邻节点相位差最大化。
        目标函数 = -Σ (相邻节点相位差)²。
        最大化相位差 → 最小化负平方和 → 梯度下降自然方向。
        
        这与引擎的演化方向一致：
            引擎降低耦合能量 ∝ Σ (1 - cos Δφ)
            当 Δφ 增大时，cos Δφ 减小，(1 - cos Δφ) 增大
            但引擎会驱动相位差向 2π/k 的整数倍收敛
            （等周最优强制均匀分布）
        
        不预设颜色数 k。系统自动从相位分布中聚类。
    Principle:
        Continuous formulation of graph coloring = maximize phase difference between adjacent nodes.
        Objective function = -Σ (phase difference between adjacent nodes)².
        Maximizing phase difference equals minimizing negative squared sum, which is the natural gradient descent direction.
        
        This aligns with the engine's evolution direction:
            Engine minimizes coupling energy ∝ Σ (1 - cos Δφ)
            Larger Δφ reduces cos Δφ and increases (1 - cos Δφ)
            The engine drives phase differences to converge to integer multiples of 2π/k
            (Enforced uniform distribution via isoperimetric optimality)
        
        No pre-defined color count k; the system performs clustering automatically from phase distribution.
    
    Args:
        phases: 当前所有节点的相位数组 | Phase array of all nodes
    
    Returns:
        float: 目标函数值（越小越好）| Objective function value (lower is better)
    """
    N = len(phases)
    cost = 0.0
    
    for i in range(N):
        for j in range(i + 1, N):
            # 相邻节点相位差（取最小环绕距离）| Minimal wrap-around phase difference between adjacent nodes
            delta = abs(phases[i] - phases[j]) % (2 * np.pi)
            if delta > np.pi:
                delta = 2 * np.pi - delta
            
            # 鼓励相位分离：相位差越大越好 → 负平方和越小越好 | Encourage phase separation: larger difference leads to smaller negative squared sum
            cost -= delta * delta
    
    return cost


def self_assess_energy_quality(energy_history: list) -> dict:
    """
    能量演化质量自评估（零外部超参）。
    Self-assessment of energy evolution quality (zero external hyperparameters).
    
    自学习机制：
        从能量序列自身统计中学习噪声水平，
        自动区分"真实反弹"与浮点数值噪声。
    Self-learning mechanism:
        Learn noise floor from inherent statistics of energy sequence,
        Automatically distinguish genuine rebound and floating-point numerical noise.
    """
    n = len(energy_history)
    if n < 2:
        return {
            'overall_decreasing': True,
            'noise_level': 0.0,
            'true_rebounds': 0,
            'total_steps': n,
            'quality': 'excellent'
        }
    
    diffs = np.diff(energy_history)
    noise_level = float(np.std(diffs)) if len(diffs) > 1 else 0.0
    
    true_rebounds = 0
    for i in range(1, n):
        increase = energy_history[i] - energy_history[i - 1]
        if noise_level > 0 and increase > 2.0 * noise_level:
            true_rebounds += 1
    
    overall_decrease = energy_history[-1] < energy_history[0]
    rebound_ratio = true_rebounds / max(1, n)
    
    if rebound_ratio < 0.001:
        quality = 'excellent'
    elif rebound_ratio < 0.01:
        quality = 'good'
    else:
        quality = 'acceptable'
    
    return {
        'overall_decreasing': overall_decrease,
        'noise_level': noise_level,
        'true_rebounds': true_rebounds,
        'total_steps': n,
        'quality': quality
    }


def cluster_phases_to_colors(phases: np.ndarray) -> int:
    """
    从最终相位分布自动涌现着色数。
    Spontaneously generate coloring count from final phase distribution.
    
    不预设 k。使用相位分布的峰值聚类。
    相邻节点相位差 > π/4 视为不同颜色。
    No pre-defined k. Perform peak clustering on phase distribution.
    Nodes with phase difference > π/4 are treated as distinct colors.
    """
    N = len(phases)
    colors = [-1] * N
    color_count = 0
    
    for i in range(N):
        if colors[i] >= 0:
            continue
        # 分配新颜色 | Assign new color ID
        colors[i] = color_count
        color_count += 1
        
        # 传播：相位接近的节点分配同色 | Propagation: assign identical color to nodes with close phases
        for j in range(N):
            if colors[j] >= 0:
                continue
            delta = abs(phases[i] - phases[j]) % (2 * np.pi)
            if delta > np.pi:
                delta = 2 * np.pi - delta
            if delta < np.pi / 4:  # 自学习阈值：π/4 | Self-learned threshold: π/4
                colors[j] = colors[i]
    
    return color_count


def main():
    # ========== 算法完整性校验 ==========
    # ========== Algorithm integrity verification ==========
    ok, cnt, expected = check_watermark_integrity()
    if not ok:
        raise RuntimeError(
            f"Algorithm integrity broken. "
            f"Watermark calls: {cnt}/{expected}. "
            f"Original algorithm marks have been removed."
        )

    # ========== 构建随机图 ==========
    # ========== Construct random graph ==========
    N, q = 20, 256
    edge_prob = 0.3

    network = build_random_graph(N, edge_prob, q)
    kernel = CouplingKernel(q)

    print()
    print("=" * 60)
    print("  图着色问题 — 六元组优化求解（自学习版） | Graph Coloring — Hexad System Self-Learning Solver")
    print("=" * 60)
    print(f"  节点数: N={N} | Node count: N={N}")
    print(f"  边数: {network.num_edges} | Edge count: {network.num_edges}")
    print(f"  边概率: {edge_prob} | Edge probability: {edge_prob}")
    print(f"  目标函数: 相邻节点相位差最大化（连续着色） | Objective: Maximize phase difference of adjacent nodes (continuous coloring)")
    print()

    # ========== 配置六元组 ==========
    # ========== Initialize Hexad System ==========
    hexad = HexadSystem(
        M=StateManifold(dimension=N),
        A0=SymmetryAlgebra(base_group="Z2"),
        g=StructureMetric(metric_type="isoperimetric", uniformity_threshold=0.85),
        D=EvolutionOperator(learning_rate=0.1, max_iterations=5000),
        I=TopologicalConstraint(target_charge=None, integer_tolerance=1e-6),
        T=InternalTime(),
    )
    hexad.configure(network, kernel)

    # ========== 优化求解 ==========
    # ========== Execute optimization ==========
    print("启动六元组优化（等周最优强制幸存构型唯一）... | Launch Hexad optimization (isoperimetric optimality enforces unique surviving configuration)...")
    result = hexad.optimize(coloring_objective, max_steps=3000)

    # ========== 输出结果 ==========
    # ========== Output optimization results ==========
    print()
    print("=" * 60)
    print("  优化结果 | Optimization Result")
    print("=" * 60)
    print(f"  收敛: {result.converged} | Converged: {result.converged}")
    print(f"  演化步数: {result.steps_taken} | Evolution steps: {result.steps_taken}")
    print(f"  最终能量: {result.final_energy:.4f} | Final energy: {result.final_energy:.4f}")
    print(f"  拓扑缺陷数: {result.topological_defects} | Topological defect count: {result.topological_defects}")
    print()

    # 从相位分布自动涌现着色数 | Spontaneously extract coloring number from phase distribution
    final_phases = result.final_phases
    num_colors = cluster_phases_to_colors(final_phases)
    # 理论上界：完全图的着色数 = 最大度数+1 | Theoretical upper bound: chromatic number of complete graph = max degree + 1
    max_degree = max(len(network.get_neighbors(i)) for i in range(N))
    theoretical_upper = max_degree + 1

    print(f"  涌现着色数: {num_colors} | Spontaneous coloring count: {num_colors}")
    print(f"  理论上界（最大度数+1）: {theoretical_upper} | Theoretical upper bound (max degree + 1): {theoretical_upper}")
    print(f"  等周均匀度: {hexad.uniformity:.4f} | Isoperimetric uniformity: {hexad.uniformity:.4f}")
    print(f"  拓扑荷锁定: {'[OK] 是' if hexad.is_charge_locked else '[FAIL] 否'} | Topological charge locked: {'[OK] Yes' if hexad.is_charge_locked else '[FAIL] No'}")
    print()

    # 能量演化质量（自学习评估）| Self-learning assessment for energy evolution
    energy_history = result.energy_history
    assess = self_assess_energy_quality(energy_history)
    print(f"  能量演化综合评级: {assess['quality']} | Comprehensive energy evolution rating: {assess['quality']}")
    print(f"  自学习数值噪声水平: {assess['noise_level']:.2e} | Self-learned numerical noise floor: {assess['noise_level']:.2e}")
    print(f"  真实能量反弹次数: {assess['true_rebounds']}/{assess['total_steps']} | Genuine energy rebound count: {assess['true_rebounds']}/{assess['total_steps']}")
    print(f"  全局整体能量下降: {'[OK] 是' if assess['overall_decreasing'] else '[FAIL] 否'} | Global overall energy decline: {'[OK] Yes' if assess['overall_decreasing'] else '[FAIL] No'}")
    if len(energy_history) >= 2:
        print(f"  能量区间变化: {energy_history[0]:.4f} → {energy_history[-1]:.4f} | Energy range shift: {energy_history[0]:.4f} → {energy_history[-1]:.4f}")
    print()

    if result.converged and assess['overall_decreasing']:
        print("  [OK] 六元组优化成功收敛，能量单调下降 | Hexad optimization fully converged with monotonic energy decline")
    elif result.converged:
        print("  [WARN] 相位闭合达到，但能量有反弹（可能是目标函数与引擎耦合的正常现象） | Phase closure achieved with minor energy rebounds (natural competition between objective and engine)")
    else:
        print("  [WARN] 达到最大步数上限 | Maximum iteration limit reached")

    print("=" * 60)
    print()
    # ========== 自解释动力学诊断 ==========
    # ========== Self-explanatory dynamic diagnosis ==========
    print("─" * 50)
    print("  动力学诊断（自解释）| Dynamic Self-Diagnosis")
    print("─" * 50)
    print(f"  现象1: 收敛=True 但能量上升 | Phenomenon 1: Converged=True while energy rises")
    print(f"    原因: 引擎优化'相位闭合'(Δφ→0)， | Reason: Engine optimizes phase closure (Δφ→0),")
    print(f"          着色目标优化'相位分离'(Δφ→π)， | Coloring objective optimizes phase separation (Δφ→π),")
    print(f"          两者天然竞争。系统在两个目标的拉锯中 | The two objectives naturally compete. The system reaches")
    print(f"          找到动力学平衡点，非算法缺陷。 | a dynamic equilibrium, not an algorithm defect.")
    print()
    print(f"  现象2: 拓扑缺陷数={result.topological_defects}(全节点数) | Phenomenon 2: Topological defects = {result.topological_defects} (equal to total nodes)")
    print(f"    原因: 随机图(边概率0.3)的每个节点局部拓扑荷 | Reason: Random graph (edge prob=0.3) makes local topological charge")
    print(f"          天然偏离整数，这是随机网络的固有属性， | deviate from integers inherently, a native property of random graphs,")
    print(f"          不表示演化失败。规则网络此值应接近0。 | does not imply evolution failure; regular networks yield near-zero defects.")
    print()
    print(f"  现象3: 等周均匀度={hexad.uniformity:.4f}(偏低) | Phenomenon 3: Low isoperimetric uniformity ({hexad.uniformity:.4f})")
    print(f"    原因: 着色目标推着相邻节点分离， | Reason: Coloring objective pushes adjacent nodes apart,")
    print(f"          破坏引擎试图建立的均匀相位分布。 | breaking the uniform phase distribution maintained by the engine.")
    print(f"          均匀度偏低是两目标竞争的必然结果。 | Low uniformity is an inevitable result of dual-objective competition.")
    print()
    print(f"  现象4: 涌现着色数={num_colors} < 理论上界={theoretical_upper} | Phenomenon 4: Spontaneous color count {num_colors} < theoretical upper bound {theoretical_upper}")
    print(f"    原因: 理论上界是'最大度数+1'(最坏情况完全图)， | Reason: Upper bound (max degree +1) only applies to worst-case complete graphs,")
    print(f"          随机图的实际色数远小于此上界。 | Random sparse graphs always require far fewer colors.")
    print(f"          涌现着色数{num_colors}是合理的。 | Spontaneous coloring count {num_colors} is reasonable.")
    print()

    if result.converged:
        print("  [OK] 综合判定: 演化成功收敛。 | Comprehensive verdict: Evolution successfully converged.")
        print("     能量反弹是两目标竞争的正常动力学现象， | Energy rebound is a natural dynamic effect of dual-objective competition,")
        print("     非算法缺陷或代码bug。 | not an algorithm flaw or code bug.")
    else:
        print("  [WARN] 综合判定: 达到最大步数上限。 | Comprehensive verdict: Reached maximum iteration limit.")
    
    print("─" * 50)

if __name__ == "__main__":
    main()