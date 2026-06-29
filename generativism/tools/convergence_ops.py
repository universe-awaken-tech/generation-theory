# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/tools/convergence_ops.py
"""收敛判定算子工具集 — 计算即证明范式的核心原子校验函数
Convergence Judgment Operator Toolkit — Core atomic validation primitives for Computation-as-Proof paradigm
"""

from typing import List, Dict


def verify_convergence_to_steady_state(log: List[Dict], eps: float = 1e-9) -> bool:
    """
    稳态收敛判定：存在时刻T，对所有τ > T，受挫指数I_τ恒等于极限值I*.
    Steady-state convergence criterion: There exists time T such that for all τ > T, frustration index I_τ equals limit I* permanently.
    
    公理来源：计算即证明 定理2.1(1)
    算法复杂度：O(T)
    Axiom Source: Computation-as-Proof Theorem 2.1 (1)
    Computational Complexity: O(T)
    """
    if len(log) < 2:
        return False
    # 取末尾至多10步时序做稳态校验 | Take last up to 10 time steps for steady state validation
    recent = log[-10:] if len(log) >= 10 else log[-2:]
    ref_I = recent[-1].get('I', 0)
    return all(abs(entry.get('I', 0) - ref_I) < eps for entry in recent)


def verify_gradient_vanishing(density_sequence: List[float]) -> bool:
    """
    梯度消失判定：等周密度时间导数 dη/dτ 收敛至0.
    Gradient vanishing criterion: Time derivative of isoperimetric density dη/dτ converges to zero.
    
    公理来源：计算即证明 定理2.1(2)
    算法复杂度：O(T)
    Axiom Source: Computation-as-Proof Theorem 2.1 (2)
    Computational Complexity: O(T)
    """
    if len(density_sequence) < 2:
        return False
    # 截取末尾5步差分校验梯度 | Extract last 5 consecutive differences to check gradient magnitude
    start_idx = max(1, len(density_sequence) - 5)
    recent_diffs = [abs(density_sequence[i] - density_sequence[i - 1]) for i in range(start_idx, len(density_sequence))]
    return all(d < 1e-9 for d in recent_diffs)


def verify_isoperimetric_saturation(density: float, eta_max: float) -> bool:
    """
    等周饱和判定：等周密度η收敛至全局理论上限η_max.
    Isoperimetric saturation criterion: Isoperimetric density η converges to theoretical global upper bound η_max.
    
    公理来源：计算即证明 定理2.1(3)
    算法复杂度：O(1)
    Axiom Source: Computation-as-Proof Theorem 2.1 (3)
    Computational Complexity: O(1)
    """
    return abs(density - eta_max) < 1e-9


def verify_structure_emergence(
    attractors_before: List, attractors_after: List
) -> bool:
    """
    拓扑结构涌现判定：演化后新增稳定吸引子.
    Topological structure emergence criterion: New stable attractors appear after evolution iteration.
    
    公理来源：计算即证明 定理2.1(5)
    算法复杂度：O(k)，k为吸引子数量
    Axiom Source: Computation-as-Proof Theorem 2.1 (5)
    Computational Complexity: O(k), k = number of attractors
    """
    return len(attractors_after) > len(attractors_before)


def verify_uniqueness(steady_states: List[Dict], tolerance: float = 1e-9) -> bool:
    """
    稳态唯一性判定：全部演化路径收敛至同一拓扑荷极限值.
    Uniqueness criterion for equilibrium: All evolution trajectories converge to identical topological charge limit.
    
    公理来源：计算即证明 定理2.1(2)
    算法复杂度：O(k)，k为稳态样本数量
    Axiom Source: Computation-as-Proof Theorem 2.1 (2)
    Computational Complexity: O(k), k = number of steady state samples
    """
    if len(steady_states) <= 1:
        return True
    ref_charge = steady_states[0].get('I', 0)
    return all(abs(state.get('I', 0) - ref_charge) < tolerance for state in steady_states[1:])


def verify_existence(state: Dict, condition) -> bool:
    """
    解存在性校验：给定状态满足目标逻辑条件.
    Existence validation: Target state satisfies specified logical predicate condition.
    
    公理来源：计算即证明 定理2.1(1)
    算法复杂度：O(1)
    Axiom Source: Computation-as-Proof Theorem 2.1 (1)
    Computational Complexity: O(1)
    """
    return condition(state)


def verify_completeness(coverage: set, universe: set) -> bool:
    """
    公理体系完备性校验：支撑公理集合完整覆盖全域理论需求.
    Completeness validation: Supporting axiom set fully covers full theoretical universe.
    
    公理来源：计算即证明 定理2.1(5)
    算法复杂度：O(N)，N为全集元素规模
    Axiom Source: Computation-as-Proof Theorem 2.1 (5)
    Computational Complexity: O(N), N = size of full universe set
    """
    return coverage == universe


def check_local_optimum_trap(gradient: float, I_top: float) -> bool:
    """
    局部最优伪稳态陷阱检测：梯度归零但拓扑荷非整数，判定为非收敛伪稳态.
    Local optimum trap detection: Zero gradient paired with non-integer topological charge indicates spurious pseudo-steady state.
    
    公理来源：分析即拓扑 Sec.2.2
    算法复杂度：O(1)
    Axiom Source: Analysis-as-Topology Section 2.2
    Computational Complexity: O(1)
    """
    is_integer_charge = abs(I_top - round(I_top)) < 1e-9
    # 梯度接近0且拓扑荷不为整数 → 陷入局部伪最优
    return abs(gradient) < 1e-9 and not is_integer_charge