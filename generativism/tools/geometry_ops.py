# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/tools/geometry_ops.py
"""微分几何工具集 — 曲率、挠率、螺旋螺距函数、涌现可微/连续性拓扑校验
Differential Geometry Toolkit — Curvature, torsion, spiral pitch function, emergent differentiability & continuity topological verification
"""

from typing import Callable, List, Tuple
import numpy as np


def compute_pitch_function(
    beta_sequence: List[float], gamma_sequence: List[float]
) -> Callable[[float], float]:
    """
    螺距函数定义 κ = dβ/dγ，构造连续插值螺距映射。
    Pitch function definition κ = dβ/dγ, construct continuous interpolated pitch mapping.
    
    公理来源:动态复分析 Sec.3.2
    算法复杂度:O(N)
    Axiom Source: Dynamic Complex Analysis Section 3.2
    Computational Complexity: O(N)
    """
    from scipy.interpolate import interp1d
    
    # 数值微分求解 dβ/dγ | Numerical differentiation to compute dβ/dγ
    dbeta = np.gradient(beta_sequence, gamma_sequence)
    
    # 返回全局插值螺距函数 | Return global interpolated pitch function object
    return interp1d(
        gamma_sequence, dbeta,
        kind='linear',
        bounds_error=False,
        fill_value=(dbeta[0], dbeta[-1])
    )


def compute_curvature(
    r: float = None, dbeta_dgamma: float = None,
    kappa_fn: Callable = None, gamma: float = None
) -> float:
    """
    曲率计算公式二选一：
    1. 螺旋参数形式：K_curv = r/(r²+(dβ/dγ)²)
    2. 螺距函数微分形式：K_curv = |κ'|/(1+κ²)^{3/2}
    
    Two alternative curvature formulas:
    1. Parametric spiral form: K_curv = r/(r²+(dβ/dγ)²)
    2. Pitch function derivative form: K_curv = |κ'|/(1+κ²)^{3/2}
    
    公理来源:动态复分析 定理3.1 / 动态复几何 定理4.2
    算法复杂度:O(1)
    Axiom Source: Dynamic Complex Analysis Theorem 3.1 / Dynamic Complex Geometry Theorem 4.2
    Computational Complexity: O(1)
    """
    if r is not None and dbeta_dgamma is not None:
        # 固定半径螺旋参数化分支 | Fixed-radius parametric spiral branch
        denom = r * r + dbeta_dgamma * dbeta_dgamma
        return r / max(denom, 1e-12)
    elif kappa_fn is not None and gamma is not None:
        # 通用螺距函数数值微分分支 | General pitch function numerical derivative branch
        eps = 1e-6
        kappa_prime = (kappa_fn(gamma + eps) - kappa_fn(gamma - eps)) / (2 * eps)
        denom = (1.0 + kappa_fn(gamma) ** 2) ** 1.5
        return abs(kappa_prime) / max(denom, 1e-12)
    else:
        raise ValueError("Either (r, dbeta_dgamma) or (kappa_fn, gamma) must be provided")


def compute_torsion(
    r: float = None, dbeta_dgamma: float = None,
    kappa_fn: Callable = None, gamma: float = None
) -> float:
    """
    挠率计算公式二选一：
    1. 螺旋参数形式：τ = (dβ/dγ)/(r²+(dβ/dγ)²)
    2. 螺距函数通用形式：τ = κ/(1+κ²)
    
    Two alternative torsion formulas:
    1. Parametric spiral form: τ = (dβ/dγ)/(r²+(dβ/dγ)²)
    2. General pitch function form: τ = κ/(1+κ²)
    
    公理来源:动态复分析 定理3.1 / 动态复几何 定理4.2
    算法复杂度:O(1)
    Axiom Source: Dynamic Complex Analysis Theorem 3.1 / Dynamic Complex Geometry Theorem 4.2
    Computational Complexity: O(1)
    """
    if r is not None and dbeta_dgamma is not None:
        denom = r * r + dbeta_dgamma * dbeta_dgamma
        return dbeta_dgamma / max(denom, 1e-12)
    elif kappa_fn is not None and gamma is not None:
        k = kappa_fn(gamma)
        return k / (1.0 + k * k)
    else:
        raise ValueError("Either (r, dbeta_dgamma) or (kappa_fn, gamma) must be provided")


def verify_curvature_torsion_coupling(
    spiral, I: float
) -> bool:
    """
    曲率-挠率耦合积分校验：闭合环路积分 ∮ τ/κ ds = Δβ·I 为守恒常数。
    Curvature-torsion coupling integral validation: Closed loop integral ∮ τ/κ ds = Δβ·I is conserved invariant.
    
    公理来源:动态复分析 定理3.1
    算法复杂度:O(N)
    Axiom Source: Dynamic Complex Analysis Theorem 3.1
    Computational Complexity: O(N)
    """
    # 沿螺旋参数区间逐点计算挠率、曲率 | Evaluate torsion & curvature along spiral parameter range
    tau_vals = np.array([compute_torsion(kappa_fn=spiral.pitch_function, gamma=g) 
                         for g in spiral.gamma_range])
    kappa_vals = np.array([compute_curvature(kappa_fn=spiral.pitch_function, gamma=g)
                           for g in spiral.gamma_range])
    
    # 逐点计算 τ/κ，避免除零 | Element-wise τ/κ ratio with division-by-zero protection
    ratio = np.divide(tau_vals, kappa_vals, out=np.zeros_like(tau_vals), where=kappa_vals != 0)
    integral = np.trapz(ratio, spiral.gamma_range)
    
    # 校验积分与 β 总变化量 × 拓扑荷相等 | Verify integral matches Δβ multiplied by topological charge I
    return abs(integral - spiral.delta_beta * I) < 1e-6


def check_pitch_lock(pitch_fn: Callable, gamma_range: Tuple[float, float]) -> bool:
    """
    螺距锁定全纯条件校验：全域 ∂κ/∂γ = 0，螺距全局恒定。
    Pitch lock holomorphicity condition check: ∂κ/∂γ = 0 across entire domain, constant global pitch.
    
    公理来源:动态复分析 Sec.3.2 注记
    算法复杂度:O(N)
    Axiom Source: Dynamic Complex Analysis Section 3.2 Remark
    Computational Complexity: O(N)
    """
    eps = 1e-6
    # 均匀采样参数区间校验导数 | Uniformly sample parameter domain to check derivative magnitude
    gammas = np.linspace(gamma_range[0], gamma_range[1], 100)
    for g in gammas:
        kappa_prime = (pitch_fn(g + eps) - pitch_fn(g - eps)) / (2 * eps)
        if abs(kappa_prime) > 1e-6:
            return False
    return True


def compute_topological_dimension(network) -> int:
    """
    图拓扑维度 dim_top(G)，等价于连通分量数量。
    Graph topological dimension dim_top(G), equal to number of connected components.
    
    公理来源:ζ算子 定理5.3
    算法复杂度:O(N²)
    Axiom Source: ζ Operator Theorem 5.3
    Computational Complexity: O(N²)
    """
    # BFS遍历统计连通分量，遵循公理直出构造 | BFS traversal count connected components, direct axiom-compliant implementation
    visited = set()
    components = 0
    
    for i in range(network.N):
        if i not in visited:
            components += 1
            queue = [i]
            visited.add(i)
            while queue:
                node = queue.pop(0)
                for nb in network.get_neighbors(node):
                    if nb not in visited:
                        visited.add(nb)
                        queue.append(nb)
    
    return components


def compute_phase_fluctuation(theta_edges: List[float]) -> float:
    """
    边相位涨落 Δ = std({θ_{ij}})，相位场离散标准差。
    Edge phase fluctuation Δ = standard deviation of edge phase set {θ_{ij}}.
    
    公理来源:ζ算子 定理5.3
    算法复杂度:O(|E|)
    Axiom Source: ζ Operator Theorem 5.3
    Computational Complexity: O(number of edges)
    """
    if not theta_edges:
        return 0.0
    return float(np.std(theta_edges))


def construct_spiral_from_pitch(
    kappa_fn: Callable, gamma_range: Tuple[float, float], beta0: float
):
    """
    由螺距函数积分构造完整螺旋曲线：β(γ) = β₀ + ∫ κ(φ)dφ。
    Integrate pitch function to construct full spiral curve: β(γ) = β₀ + ∫ κ(φ)dφ.
    
    公理来源:动态复几何 定理3.5(几何构造定理)
    算法复杂度:O(N)
    Axiom Source: Dynamic Complex Geometry Theorem 3.5 (Geometric Construction Theorem)
    Computational Complexity: O(N)
    """
    from scipy.integrate import cumulative_trapezoid
    
    # 均匀采样参数区间 | Uniform sample parameter domain
    gammas = np.linspace(gamma_range[0], gamma_range[1], 500)
    kappa_vals = np.array([kappa_fn(g) for g in gammas])
    # 梯形累积积分得到β曲线 | Cumulative trapezoid integration to obtain β curve
    beta_vals = np.concatenate([[beta0], beta0 + cumulative_trapezoid(kappa_vals, gammas)])
    
    return {
        'gamma': gammas,
        'beta': beta_vals,
        'kappa': kappa_vals
    }


def check_emergent_differentiability(
    local_phases: List[float], coupling_strengths: List[float]
) -> bool:
    """
    涌现可微性校验：稳态构型局部相位变化率均匀，差分标准差占比极小。
    Emergent differentiability check: Local phase variation rate of equilibrium configuration is uniform with tiny differential standard deviation ratio.
    
    公理来源:动态复几何 定理3.0
    算法复杂度:O(N)
    Axiom Source: Dynamic Complex Geometry Theorem 3.0
    Computational Complexity: O(N)
    """
    if len(local_phases) < 3:
        return True
    
    # 计算相邻相位差分离散度 | Calculate discrete variation of adjacent phase differences
    diffs = np.diff(local_phases)
    std_ratio = np.std(diffs) / (np.mean(np.abs(diffs)) + 1e-12)
    
    # 离散度小于阈值判定为光滑可微涌现构型 | Low variation ratio indicates smooth emergent differentiable configuration
    return std_ratio < 0.1


def check_emergent_continuity(
    phases: List[int],
    topology_distance: np.ndarray,
    delta_phi_star: int
) -> bool:
    """
    涌现连续性ε-δ校验：∀ε>0, ∃δ>0: 拓扑距离d(x,y)<δ ⇒ |φ(x)-φ(y)|<ε。
    Emergent continuity ε-δ criterion: ∀ε>0, ∃δ>0: Topology distance d(x,y)<δ ⇒ |φ(x)-φ(y)|<ε.
    
    公理来源:拓扑桥梁 定理2.4
    算法复杂度:O(N²)
    Axiom Source: Topology Bridge Theorem 2.4
    Computational Complexity: O(N²)
    """
    N = len(phases)
    eps = 1.0 / delta_phi_star if delta_phi_star > 0 else 0.1
    
    # 遍历全部点对校验连续条件 | Iterate all vertex pairs to verify continuity condition
    for i in range(N):
        for j in range(i + 1, N):
            d = topology_distance[i, j]
            if d < delta_phi_star:
                phase_diff = abs(phases[i] - phases[j])
                if phase_diff > eps:
                    return False
    return True