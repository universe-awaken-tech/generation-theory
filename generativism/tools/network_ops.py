# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/tools/network_ops.py
"""像素网络拓扑操作工具集 — 拓扑洞缺陷检测、单连通判定、离散等周能量与重整化算子
Pixel Network Topology Operation Toolkit — Topological hole defect detection, simple connectivity check, discrete isoperimetric energy & renormalization operators
"""

from typing import List, Tuple, Set
import numpy as np
from collections import deque
# 【修复点】替换顶层generativism全局导入，改为同包相对导入phase_ops
from .phase_ops import compute_local_topological_charge, compute_path_winding_number
from generativism.core import Pixel, PixelNetwork


def check_triangle_inequality(
    kappa_ij: float, kappa_jh: float, kappa_ih: float
) -> bool:
    """
    局部三角不等式校验：1/κ_{ih} ≤ 1/κ_{ij} + 1/κ_{jh}。
    Local triangle inequality verification: 1/κ_{ih} ≤ 1/κ_{ij} + 1/κ_{jh}.
    
    公理来源：公理篇 引理2.12
    算法复杂度：O(1)
    Axiom Source: Axiom Volume Lemma 2.12
    Computational Complexity: O(1)
    """
    # 任意耦合强度趋近0直接不满足 | Return false if any coupling strength approaches zero
    if min(kappa_ij, kappa_jh, kappa_ih) < 1e-12:
        return False
    return (1.0 / kappa_ih) <= (1.0 / kappa_ij) + (1.0 / kappa_jh)


def compute_isoperimetric_energy(kappa: List[float]) -> float:
    """
    离散等周能量泛函定义 E[C] = Σ 1/κ_{k,k+1}。
    Discrete isoperimetric energy functional definition E[C] = Σ 1/κ_{k,k+1}.
    
    公理来源：公理篇 引理3.11（离散下降引理）
    算法复杂度：O(N)，N为边界边数量
    Axiom Source: Axiom Volume Lemma 3.11 (Discrete Descent Lemma)
    Computational Complexity: O(N), N = number of boundary edges
    """
    if not kappa:
        return float('inf')
    # 极小值防除零保护 | Divide-by-zero protection with lower bound
    return sum(1.0 / max(k, 1e-12) for k in kappa)


def apply_adjacent_average(delta_k: int, delta_k1: int) -> Tuple[int, int]:
    """
    相邻相位差平均重整操作R：(Δ_k, Δ_{k+1}) ↦ ((Δ_k+Δ_{k+1})/2, (Δ_k+Δ_{k+1})/2)。
    整数除法保证离散相位空间不变性。
    Adjacent averaging renormalization operator R: (Δ_k, Δ_{k+1}) ↦ ((Δ_k+Δ_{k+1})/2, (Δ_k+Δ_{k+1})/2).
    Integer division preserves discrete phase space property.
    
    公理来源：公理篇 引理3.11(离散下降引理)
    算法复杂度：O(1)
    Axiom Source: Axiom Volume Lemma 3.11 (Discrete Descent Lemma)
    Computational Complexity: O(1)
    """
    avg = (delta_k + delta_k1) // 2
    return (avg, avg)


def check_iterative_convergence(
    evolution_fn, max_steps: int, tolerance: float = 1e-9
) -> Tuple[bool, int]:
    """
    有限离散状态演化收敛校验：有限状态系统必然在有限迭代步数内达到稳态。
    Finite discrete state evolution convergence test: finite state system must reach steady state within limited iterations.
    
    参数：
        evolution_fn：无参迭代函数，每次返回当前完整状态数组
        max_steps：迭代最大上限
        tolerance：状态变化收敛容差
    返回：(是否收敛, 收敛/终止步数)
    Args:
        evolution_fn: Zero-argument iterative function returning full state array each call
        max_steps: Hard upper iteration limit
        tolerance: State variation convergence tolerance
    Returns: (converged_flag, total_steps_executed)
    
    公理来源：拓扑桥梁 定理2.3（有限状态收敛定理）
    算法复杂度：O(N²·max_steps)，N为状态维度
    Axiom Source: Topology Bridge Theorem 2.3 (Finite State Convergence Theorem)
    Computational Complexity: O(N²·max_steps), N = state dimension size
    """
    prev_state = None
    for step in range(max_steps):
        current_state = evolution_fn()
        if prev_state is not None:
            # 全局最大差值判定稳态 | Global maximum element-wise difference for steady state check
            diff = np.max(np.abs(np.array(current_state) - np.array(prev_state)))
            if diff < tolerance:
                return (True, step + 1)
        prev_state = current_state
    # 达到最大步数未收敛
    return (False, max_steps)


def detect_holes_dynamic(
    network, phases: List[int], q: int
) -> List:
    """
    动态拓扑缺陷（孔洞）检测：识别局部拓扑荷I(C)≠0且满足极小区域条件的像素单元。
    Dynamic topological hole defect detection: Identify minimal pixel regions with non-zero local topological charge I(C) ≠ 0.
    
    公理来源：动态拓扑学 定义3.2（拓扑缺陷标准定义）
    算法复杂度：O(N)，N为网络总像素数
    Axiom Source: Dynamic Topology Definition 3.2 (Standard definition of topological defects)
    Computational Complexity: O(N), N = total pixel count of network
    """
    defects = []
    visited = set()

    for i in range(network.N):
        if i in visited:
            continue
        neighbors = list(network.get_neighbors(i))
        
        # 构造局部映射：全局ID → 局部子网络下标
        node_index_map = {i: 0}
        temp_pixels = [Pixel(phi=phases[i], tau=0, alpha=10, b=0, g=0, rho=1)]
        temp_edges = []
        # 录入邻域像素，建立全局ID到局部下标映射
        local_neighbor_idx = []
        for local_sub, nidx in enumerate(neighbors, start=1):
            node_index_map[nidx] = local_sub
            temp_pixels.append(Pixel(phi=phases[nidx], tau=0, alpha=10, b=0, g=0, rho=1))
            temp_edges.append((0, local_sub, 1.0))
            local_neighbor_idx.append(local_sub)

        temp_net = PixelNetwork(temp_pixels, temp_edges, q)
        temp_phases = [p.phi for p in temp_net.pixels]
        
        # 【核心修复】传入局部下标0、局部相位列表、局部邻域下标，不再使用全局ID
        local_I = compute_local_topological_charge(
            i=0,
            phases=temp_phases,
            neighbors=local_neighbor_idx,
            q=q
        )

        if abs(local_I) > 1e-9:
            defects.append({
                'position': i,
                'charge': abs(local_I),
                'neighbors': neighbors
            })
            visited.add(i)

    return defects

def compute_genus_dynamic(defects: List) -> int:
    """
    动态亏格计算公式：g = ½ Σ |I_i|，亏格等于全部独立拓扑荷绝对值总和的一半取整。
    Dynamic genus calculation formula: g = ½ Σ |I_i|, genus equals half the sum of absolute values of all independent topological charges.
    
    公理来源：动态拓扑学 定义4.3（曲面亏格拓扑定义）
    算法复杂度：O(k)，k为检测到的拓扑缺陷数量
    Axiom Source: Dynamic Topology Definition 4.3 (Topological definition of surface genus)
    Computational Complexity: O(k), k = number of detected topological defects
    """
    if not defects:
        return 0
    total_charge = sum(abs(d.get('charge', 0)) for d in defects)
    return int(total_charge // 2)


def check_simple_connectivity(
    network, phases: List[int], q: int
) -> bool:
    """
    单连通流形判定：整张网络不存在任何拓扑孔洞缺陷，所有闭合环路拓扑荷I=0。
    Simple connected manifold check: Network contains zero topological holes, all closed cycles carry zero topological charge I=0.
    
    公理来源：动态拓扑学 定义4.2（单连通拓扑判据）
    算法复杂度：O(N)
    Axiom Source: Dynamic Topology Definition 4.2 (Simply-connected topological criterion)
    Computational Complexity: O(N)
    """
    # 无拓扑孔洞即单连通 | Zero topological holes implies simple connectivity
    return len(detect_holes_dynamic(network, phases, q)) == 0


def check_strong_coupling_regime(kappa: np.ndarray, omega: List[float]) -> bool:
    """
    强耦合区间判定标准：对任意像素对 i,j 满足 κ_{ij} ≫ |ω_i − ω_j|。
    Strong coupling regime criterion: For all pixel pairs i,j, κ_{ij} ≫ |ω_i − ω_j| holds.
    
    公理来源：动态拓扑学 定义3.3（强弱耦合分区判据）
    算法复杂度：O(N²)，N为像素总数
    Axiom Source: Dynamic Topology Definition 3.3 (Strong/weak coupling partition criterion)
    Computational Complexity: O(N²), N = total pixel count
    """
    N = len(omega)
    for i in range(N):
        for j in range(i + 1, N):
            if kappa[i, j] < 1e-12:
                continue
            # 耦合强度不足十倍频差则判定为弱耦合 | Coupling less than 10x frequency difference = weak coupling
            if kappa[i, j] <= 10 * abs(omega[i] - omega[j]):
                return False
    return True


def verify_phase_locking(phase_diffs: List[float], threshold: float = 0.01) -> bool:
    """
    相位锁定稳态校验：强耦合极限下相位差收敛至0或π。
    Phase-locked steady state verification: Phase differences converge to 0 or π under strong coupling limit.
    
    公理来源：动态拓扑学 命题3.1（相位锁定收敛条件）
    算法复杂度：O(N)
    Axiom Source: Dynamic Topology Proposition 3.1 (Phase locking convergence condition)
    Computational Complexity: O(N)
    """
    for d in phase_diffs:
        d_mod = d % (2 * np.pi)
        # 映射至 [0, π] 最短相位区间 | Map phase difference into minimal interval [0, π]
        if d_mod > np.pi:
            d_mod = 2 * np.pi - d_mod
        # 距离0与π均超出容差则未锁定 | Deviation beyond threshold means phase unlocked
        if min(d_mod, abs(d_mod - np.pi)) > threshold:
            return False


def verify_first_principle(cycle: List[int], phases: List[int], q: int) -> bool:
    """
    拓扑第一性原理环路积分校验：∮ dφ = 2π·I，I必须为整数拓扑荷。
    First topological principle cycle integral verification: ∮ dφ = 2π·I, I must be integer topological charge.
    
    参数：
        cycle：闭合环路像素索引序列
        phases：全局像素相位列表
        q：相位空间模数
    返回：拓扑荷为整数返回True，否则False
    Args:
        cycle: Closed cycle pixel index sequence
        phases: Global pixel phase value list
        q: Phase space modulus
    Returns: True if topological charge is integer, False otherwise
    
    公理来源：动态拓扑学 Sec.2.2（环路拓扑荷整数约束）
    算法复杂度：O(|C|)，|C|为环路节点数量
    Axiom Source: Dynamic Topology Section 2.2 (Integer constraint for cycle topological charge)
    Computational Complexity: O(|C|), |C| = number of vertices on cycle
    """
    I = compute_path_winding_number(cycle, phases, q)
    # 数值容差判定整数 | Integer validation with numerical tolerance
    return abs(I - round(I)) < 1e-9