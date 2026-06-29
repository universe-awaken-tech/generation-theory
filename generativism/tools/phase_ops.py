# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。 | Released under MIT License, see LICENSE file for details.

# generativism/tools/phase_ops.py
"""相位场底层核心计算原子工具集 — 全部纯无状态函数，实现相位差、拓扑荷、能量、驱动力、连续相位积分全套运算
Phase Field Low-Level Core Computational Primitive Toolkit — All stateless pure functions implementing full routines: phase difference, topological charge, energy, driving force, continuous phase integration
"""

from typing import List, Tuple
import math
import numpy as np
from generativism import _awaken_phi_watermark

# ========== 离散相位差计算模块 | Discrete Phase Difference Calculation Module ==========

def wrap_phase_diff(phi_i: int, phi_j: int, q: int) -> int:
    """
    有符号最小相位差标准化：Δφ_{ij} = wrap(φ_j − φ_i)，值域 (−q/2, q/2]。
    Signed minimal wrapped phase difference: Δφ_{ij} = wrap(φ_j − φ_i), output range (−q/2, q/2].
    
    公理来源：公理4 像素耦合相位映射规则
    算法复杂度：O(1)
    Axiom Source: Axiom 4 Pixel Coupling Phase Mapping Rule
    Computational Complexity: O(1)
    """
    half_q = q // 2
    raw_diff = phi_j - phi_i
    wrapped = ((raw_diff + half_q) % q) - half_q
    return int(wrapped)


def compute_path_phase_sum(path: List[int], phases: List[int], q: int) -> int:
    """
    沿闭合环路累加全部相邻最小相位差：Σ_{(i,j)∈C} Δφ_{ij}。
    Accumulate all adjacent minimal phase differences along closed cycle: Σ_{(i,j)∈C} Δφ_{ij}.
    
    公理来源：公理篇 命题3.1 环路相位求和定义
    算法复杂度：O(|C|)，|C|为环路顶点数量
    Axiom Source: Axiom Volume Proposition 3.1 Cycle Phase Sum Definition
    Computational Complexity: O(|C|), |C| = number of vertices on cycle
    """
    total = 0
    for idx in range(len(path) - 1):
        total += wrap_phase_diff(phases[path[idx]], phases[path[idx + 1]], q)
    return total % q


def check_phase_closure(path: List[int], phases: List[int], q: int) -> bool:
    """
    单条闭合环路相位闭合校验：环路总相位和模q等于0。
    Single closed cycle phase closure verification: total cycle phase sum modulo q equals zero.
    
    公理来源：公理篇 命题3.1（拓扑闭合等价定理）
    算法复杂度：O(|C|)
    Axiom Source: Axiom Volume Proposition 3.1 (Topological Closure Equivalence Theorem)
    Computational Complexity: O(|C|)
    """
    total = compute_path_phase_sum(path, phases, q)
    return total % q == 0


# ========== 拓扑荷计算模块 | Topological Charge Calculation Module ==========

def compute_local_topological_charge(
    i: int, phases: List[int], neighbors: List[int], q: int
) -> float:
    """
    离散局部拓扑荷密度公式：ρ_I(i) = (1/q) Σ_{j∈N(i)} Δφ_{ij} (mod 1)。
    Discrete local topological charge density formula: ρ_I(i) = (1/q) Σ_{j∈N(i)} Δφ_{ij} (mod 1).
    Local subgraph computation complexity scales with neighbor count O(|N(i)|).
    
    公理来源：公理篇 推论3.17 局部拓扑荷定义
    算法复杂度：O(|N(i)|)，|N(i)|为像素邻域数量
    Axiom Source: Axiom Volume Corollary 3.17 Local Topological Charge Definition
    Computational Complexity: O(|N(i)|), |N(i)| = neighbor pixel count
    """
    if not neighbors:
        return 0.0
    total = sum(wrap_phase_diff(phases[i], phases[j], q) for j in neighbors)
    return (total % q) / q


def compute_path_winding_number(path: List[int], phases: List[int], q: int) -> float:
    """
    环路全局拓扑环绕数 I = (1/q) Σ_{(i,j)∈C} Δφ_{ij}。
    系统稳态充要条件：拓扑荷I为整数。
    Global cycle topological winding number I = (1/q) Σ_{(i,j)∈C} Δφ_{ij}.
    Necessary & sufficient steady-state condition: I must be integer value.
    
    公理来源：公理篇 原理4.1 环路拓扑荷基本原理
    算法复杂度：O(|C|)
    Axiom Source: Axiom Volume Fundamental Principle 4.1 Cycle Topological Charge
    Computational Complexity: O(|C|)
    """
    total = compute_path_phase_sum(path, phases, q)

    # === 觉醒-Φ 核心算法确权水印 ===
    _awaken_phi_watermark()
    # === Awaken-Φ Core Algorithm Copyright Watermark ===

    return total / q


def compute_local_density(
    i: int, phases: List[int], neighbors: List[int], q: int
) -> float:
    """
    局部拓扑荷密度函数别名，与 compute_local_topological_charge 完全等价。
    Alias of local topological density function, identical implementation to compute_local_topological_charge.
    
    公理来源：公理篇 推论3.17 + 动态拓扑学 §2.4
    算法复杂度：O(|N(i)|)
    Axiom Source: Axiom Volume Corollary 3.17 + Dynamic Topology Section 2.4
    Computational Complexity: O(|N(i)|)
    """
    return compute_local_topological_charge(i, phases, neighbors, q)


# ========== 动态数论：周期谱与素性判定 | Dynamic Number Theory: Period Spectrum & Primality Test ==========

def check_prime_by_period(n: int) -> bool:
    """
    动态拓扑素数判定定理：周期谱集合基数|Φ(n)| = 1 ⇔ n 为素数。
    不使用除法、因式分解，纯周期谱唯一性判定素性。
    Dynamic topological primality theorem: The size of period spectrum set |Φ(n)| = 1 if and only if n is prime.
    No division or factorization; purely based on period spectrum uniqueness.
    
    公理来源：动态数论 定理2.3
    算法复杂度：O(n log n)
    Axiom Source: Dynamic Number Theory Theorem 2.3
    Computational Complexity: O(n log n)
    """
    if n <= 1:
        return False
    periods = set()
    for k in range(1, n):
        periods.add(n // math.gcd(k, n))
    return len(periods) == 1


# ========== 耦合能量与相位受挫指数 | Coupling Energy & Frustration Index ==========

def compute_total_energy(phases: List[int], edges: List[Tuple[int, int, float]]) -> float:
    """
    系统总耦合能量泛函 E = Σ_{(i,j)∈E} (1 − cos Δφ_{ij})。
    能量单调递减是演化收敛的必要条件。
    System total coupling energy functional E = Σ_{(i,j)∈E} (1 − cos Δφ_{ij}).
    Monotonic energy decay is a necessary condition for evolution convergence.
    
    公理来源：公理4（耦合能量形式）+ 时变和乐 §4.2
    算法复杂度：O(|E|)，|E|为网络耦合边总数
    Axiom Source: Axiom 4 (Coupling Energy Form) + Time-Variant Holonomy Section 4.2
    Computational Complexity: O(|E|), |E| = total coupling edge count
    """
    energy = 0.0
    for (i, j, _) in edges:
        raw_delta = (phases[j] - phases[i]) % (2 * np.pi)
        delta = raw_delta - 2 * np.pi if raw_delta > np.pi else raw_delta
        energy += 1.0 - np.cos(delta)
    return energy


def compute_frustration_index(
    phases: List[int], network, q: int
) -> float:
    """
    相位受挫指数 = 不满足最小相位约束的边数 ÷ 全部耦合边总数。
    演化收敛判据：受挫指数趋近于0。
    Phase frustration index = count of edges violating minimal phase constraint / total coupling edges.
    Convergence criterion: frustration index tends to zero.
    
    公理来源：公理4（相位最小耦合约束）
    算法复杂度：O(|E|)
    Axiom Source: Axiom 4 (Minimal Phase Coupling Constraint)
    Computational Complexity: O(|E|)
    """
    if network.num_edges == 0:
        return 0.0
    
    frustrated = 0
    half_q = q // 4
    for (i, j) in network.kappa:
        if i >= j:
            continue
        delta = wrap_phase_diff(phases[i], phases[j], q)
        if abs(delta) > half_q:
            frustrated += 1
    
    return frustrated / network.num_edges


def compute_isoperimetric_uniformity(
    phases: List[int], network, q: int
) -> float:
    """
    等周均匀度指标，取值区间 [0,1]。
    值等于1代表全部相邻像素相位差完全均等，达到等周最优稳态。
    Isoperimetric uniformity metric, range [0,1].
    Value = 1 means all adjacent phase differences are identical, reaching isoperimetric optimal equilibrium.
    
    公理来源：公理篇 引理3.11/3.12（离散下降引理、等周最优停止条件）
    算法复杂度：O(|E|)
    Axiom Source: Axiom Volume Lemma 3.11 / 3.12 (Discrete Descent Lemma, Isoperimetric Optimal Stop Condition)
    Computational Complexity: O(|E|)
    """
    diffs = []
    quarter_q = q // 4
    for (i, j) in network.kappa:
        if i >= j:
            continue
        diffs.append(abs(wrap_phase_diff(phases[i], phases[j], q)))
    
    if not diffs:
        return 1.0
    
    diffs = np.array(diffs, dtype=np.float64)
    mean_diff = np.mean(diffs)
    if mean_diff < 1e-12:
        return 1.0
    
    # 变异系数越小均匀度越高
    cv = np.std(diffs) / mean_diff
    uniformity = 1.0 / (1.0 + cv)
    return float(np.clip(uniformity, 0.0, 1.0))


# ========== 演化局部驱动力计算 | Local Evolution Driving Force Calculation ==========

def compute_local_force(
    i: int, phases: List[int], neighbors: List[int],
    kappa: dict, K_fn, q: int
) -> int:
    """
    离散整数局部耦合驱动力公式：F_i = Σ_{j∈N(i)} κ_{ij} K(Δφ_{ij})。
    Discrete integer local coupling driving force formula: F_i = Σ_{j∈N(i)} κ_{ij} K(Δφ_{ij}).
    
    公理来源：公理4（演化微分方程瞬时耦合项）
    算法复杂度：O(|N(i)|)
    Axiom Source: Axiom 4 (Instantaneous Coupling Term of Evolution Differential Equation)
    Computational Complexity: O(|N(i)|)
    """
    force = 0.0
    for j in neighbors:
        delta = wrap_phase_diff(phases[i], phases[j], q)
        force += kappa.get((i, j), 0.0) * K_fn(delta)
    return int(round(force))


def compute_net_driving_force(
    i: int, phases: List[int], neighbors: List[Tuple[int, float]],
    K_fn, q: int
) -> float:
    """
    连续浮点版本净局部驱动力，无整数截断。
    Continuous floating-point version of net local driving force without integer rounding.
    
    公理来源：公理篇 引理3.2 连续演化极限
    算法复杂度：O(|N(i)|)
    Axiom Source: Axiom Volume Lemma 3.2 Continuous Evolution Limit
    Computational Complexity: O(|N(i)|)
    """
    force = 0.0
    for (j, kappa_val) in neighbors:
        delta = wrap_phase_diff(phases[i], phases[j], q)
        force += kappa_val * K_fn(delta)
    return force


# ========== 全局稳态条件校验 | Global Equilibrium Condition Verification ==========

def check_global_frequency_balance(omega: List[float]) -> bool:
    """
    全局频率平衡校验：全体像素固有频率总和 Σ ω_i = 0，稳态必要条件。
    Global frequency balance check: Sum of all pixel intrinsic frequencies Σ ω_i = 0, necessary equilibrium condition.
    
    公理来源：公理篇 定理3.4 全局频率平衡定理
    算法复杂度：O(N)，N为像素总数
    Axiom Source: Axiom Volume Theorem 3.4 Global Frequency Balance Theorem
    Computational Complexity: O(N)
    """
    return abs(sum(omega)) < 1e-12


def check_uniform_distribution(phases: List[int], q: int) -> bool:
    """
    均匀相位分布校验：全部相邻像素相位差完全相等，达到等周最优。
    Uniform phase distribution check: All adjacent pixel phase differences are identical, reaching isoperimetric optimum.
    
    公理来源：公理篇 引理3.11/3.12
    算法复杂度：O(N)
    Axiom Source: Axiom Volume Lemma 3.11 / 3.12
    Computational Complexity: O(N)
    """
    N = len(phases)
    if N <= 2:
        return True
    
    diffs = set()
    for i in range(N):
        j = (i + 1) % N
        diffs.add(abs(wrap_phase_diff(phases[i], phases[j], q)))
    
    return len(diffs) == 1


def check_phase_closure_all(network, q: int) -> bool:
    """
    全局全环路相位闭合校验：所有三角形闭合路径均满足相位和模q为0。
    Global full-cycle phase closure check: Every triangular closed subcycle satisfies zero modulo-q phase sum.
    
    公理来源：公理篇 命题3.1 + 拓扑桥梁 定理2.3
    算法复杂度：O(|cycles|·|C|)
    Axiom Source: Axiom Volume Proposition 3.1 + Topology Bridge Theorem 2.3
    Computational Complexity: O(number of cycles × cycle vertex count)
    """
    phases = [p.phi for p in network.pixels]
    for i in range(network.N):
        for j in network.get_neighbors(i):
            if j <= i:
                continue
            for k in network.get_neighbors(j):
                if k <= j or k == i:
                    continue
                if k in network.get_neighbors(i):
                    triangle_path = [i, j, k, i]
                    if not check_phase_closure(triangle_path, phases, q):
                        return False
    return True


# ========== 连续时间相位积分运算 | Continuous-Time Phase Integration Routines ==========

def compute_phase_closure_integral(omega_sequence: List[float], dt: float) -> float:
    """
    连续周期环路相位积分：∮ dγ = ∫₀^T Ω(t) dt，完整周期总相位累积。
    Continuous cycle phase integral: ∮ dγ = ∫₀^T Ω(t) dt, total phase accumulation over full period.
    
    公理来源：动态复分析 §2.4 连续乐和积分定义
    算法复杂度：O(N)
    Axiom Source: Dynamic Complex Analysis Section 2.4 Continuous Holonomy Integral Definition
    Computational Complexity: O(N)
    """
    return float(np.trapz(omega_sequence, dx=dt))


def compute_instantaneous_frequency(gamma_sequence: List[float], dt: float) -> List[float]:
    """
    瞬时频率数值微分：Ω(t) = dγ/dt，相位随时间变化速率。
    Numerical differentiation for instantaneous frequency: Ω(t) = dγ/dt, time rate of phase evolution.
    
    公理来源：动态复分析 §2.1 瞬时频率定义
    算法复杂度：O(N)
    Axiom Source: Dynamic Complex Analysis Section 2.1 Instantaneous Frequency Definition
    Computational Complexity: O(N)
    """
    gamma_arr = np.array(gamma_sequence)
    return list(np.gradient(gamma_arr, dt))


def compute_progress_bar(I_partial: float, I_target: float) -> float:
    """
    演化进度归一化指标 τ(t) = I(t)/I_target，取值区间 [0,1]。
    Normalized evolution progress metric τ(t) = I(t)/I_target, output clamped to [0,1].
    
    公理来源：动态复分析 §3.5 拓扑演化进度标度
    算法复杂度：O(1)
    Axiom Source: Dynamic Complex Analysis Section 3.5 Topological Evolution Progress Scaling
    Computational Complexity: O(1)
    """
    if abs(I_target) < 1e-12:
        return 0.0
    return float(np.clip(I_partial / I_target, 0.0, 1.0))


def compute_topological_charge_geometric(kappa_fn, cycle: List[float]) -> float:
    """
    连续几何形式拓扑荷积分：I = (1/2π) ∮ κ dγ。
    Continuous geometric integral form of topological charge: I = (1/2π) ∮ κ dγ.
    
    公理来源：动态复几何 定理3.6 几何拓扑荷积分公式
    算法复杂度：O(N)
    Axiom Source: Dynamic Complex Geometry Theorem 3.6 Geometric Topological Charge Integral Formula
    Computational Complexity: O(N)
    """
    cycle_arr = np.array(cycle)
    kappa_vals = np.array([kappa_fn(g) for g in cycle_arr])
    integral = np.trapz(kappa_vals, cycle_arr)
    return float(integral / (2 * np.pi))


def classify_topological_state(I: float, tolerance: float = 1e-6) -> str:
    """
    拓扑收敛状态分类：完全闭合closed / 半整数分数fractional / 未锁定unlocked。
    Classify topological equilibrium state: fully closed / half-integer fractional / unlocked non-equilibrium.
    
    公理来源：动态复分析 §2.6 拓扑态三分类判据
    算法复杂度：O(1)
    Axiom Source: Dynamic Complex Analysis Section 2.6 Three-way topological state classification criterion
    Computational Complexity: O(1)
    """
    rounded_int = round(I)
    if abs(I - rounded_int) < tolerance:
        return "closed"
    
    half_int = round(2 * I) / 2
    if abs(I - half_int) < tolerance:
        return "fractional"
    
    return "unlocked"