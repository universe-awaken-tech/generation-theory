# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/hexad/components.py
"""六元组六个独立组件数据结构定义
Data structure definitions for six independent Hexad system components
"""

from typing import List, Tuple, Optional, Callable
import numpy as np
from dataclasses import dataclass, field


@dataclass
class StateManifold:
    """
    M 组件:状态流形.
    Component M: State Manifold.
    
    定义系统的搜索空间--所有可能解的拓扑载体.
    Defines the system search space -- topological carrier of all feasible solutions.
    
    公理来源:公理4(像素耦合网络定义状态空间)
    Axiom Source: Axiom 4 (Pixel coupling network defines global state space)
    """
    dimension: int                          # 流形维度 | Manifold dimension count
    boundary_conditions: Optional[str] = None  # 边界条件: 'periodic', 'fixed', 'free' | Boundary condition mode
    metric: Optional[np.ndarray] = None         # 可选预定义度量张量 | Optional pre-defined metric tensor
    
    def __post_init__(self):
        """实例后置校验：维度必须为正 | Post-initialization validation: dimension must be positive integer"""
        if self.dimension <= 0:
            raise ValueError("State manifold dimension must be positive")


@dataclass
class SymmetryAlgebra:
    """
    A₀ 组件:初始对称代数.
    Component A₀: Initial Symmetry Algebra.
    
    编码系统的基本对称结构--公理4半周期反对称性的代数签名.
    初始为 Z₂(对合自同构 S),在演化中可涌现更高阶对称性.
    Encodes fundamental symmetric structure of the system -- algebraic signature of Axiom 4 half-period antisymmetry.
    Base group Z₂ (involution automorphism S); higher-order symmetries may emerge during evolution.
    
    公理来源:公理4(半周期反对称性 -> 结构保持群 Z₂)
    Axiom Source: Axiom 4 (Half-period antisymmetry induces structure-preserving group Z₂)
    """
    base_group: str = "Z2"           # 基础对称群标识 | Base symmetry group identifier
    additional_generators: int = 0   # 额外高阶对称生成元数量 | Count of extra higher-order symmetry generators
    
    @property
    def total_generators(self) -> int:
        """总对称生成元数量 | Total count of all symmetry generators"""
        base_count = 2 if self.base_group == "Z2" else 1
        return base_count + self.additional_generators


@dataclass
class StructureMetric:
    """
    g 组件:结构度量.
    Component g: Structure Metric.
    
    定义状态空间中“距离”和“信息密度”的度量方式.
    等周均匀度是核心指标--均匀度为1时,幸存构型唯一.
    Defines measurement rule for geometric distance and information density over state manifold.
    Isoperimetric uniformity is core metric; uniformity = 1 guarantees unique surviving configuration.
    
    公理来源:公理5(关联涌现原理)+ 公理篇 引理3.11/3.12
    Axiom Source: Axiom 5 (Correlation Emergence Principle) + Axiom Volume Lemma 3.11 / 3.12
    """
    metric_type: str = "isoperimetric"  # 度量类型: 'isoperimetric', 'information_density' | Metric calculation mode
    uniformity_threshold: float = 0.95  # 等周均匀度收敛判定阈值 | Convergence threshold for isoperimetric uniformity


@dataclass
class EvolutionOperator:
    """
    D 组件:演化算子.
    Component D: Evolution Operator.
    
    驱动系统沿梯度方向演化.对应公理3的骨架层 S.
    Drives system gradient descent evolution, corresponding to Axiom 3 Skeleton Layer S.
    
    公理来源:公理3(生成演化)+ 公理4(像素耦合)
    Axiom Source: Axiom 3 (Generative Evolution) + Axiom 4 (Pixel Phase Coupling)
    """
    learning_rate: float = 0.1      # 仅六元组内部自适应使用(带显式目标函数) | Internal adaptive step size (only used with explicit objective)
    momentum: float = 0.0           # 动量项，加速收敛抑制震荡 | Momentum coefficient for faster convergence & oscillation suppression
    max_iterations: int = 10000     # 演化迭代安全上限 | Hard upper iteration safety limit
    
    def __post_init__(self):
        """参数合法性校验 | Parameter range validation"""
        if self.learning_rate <= 0:
            raise ValueError("Learning rate must be positive")
        if self.max_iterations <= 0:
            raise ValueError("Max iterations must be positive")


@dataclass
class TopologicalConstraint:
    """
    I 组件:拓扑约束.
    Component I: Topological Constraint.
    
    拓扑荷必须锁定为整数--这是等周最优的必然结果.
    收敛判据:frustration_index = 0 且 topological_defects = 0.
    Topological charge must converge to integer values, mandatory consequence of isoperimetric optimality.
    Global convergence criterion: frustration_index = 0 and zero topological defects.
    
    公理来源:公理篇 命题3.1 + 定理4.2 + 定义5.1
    Axiom Source: Axiom Volume Proposition 3.1 + Theorem 4.2 + Definition 5.1
    """
    target_charge: Optional[float] = None  # 指定目标拓扑荷，None 自动适配整数约束 | Target winding number; None enables automatic integer lock
    integer_tolerance: float = 1e-6        # 整数判定误差容限 | Numerical tolerance for integer charge validation
    
    def is_satisfied(self, charge: float) -> bool:
        """验证当前拓扑荷是否满足整数约束 | Check whether given topological charge satisfies integer constraint"""
        if self.target_charge is not None:
            return abs(charge - self.target_charge) < self.integer_tolerance
        return abs(charge - round(charge)) < self.integer_tolerance


@dataclass
class InternalTime:
    """
    T 组件:内禀时间.
    Component T: Internal Intrinsic Time.
    
    记录演化的有效步数.不同于外部时钟--仅在有差异的步上递增.
    Tracks effective evolution steps, distinct from external wall-clock; only increments when system state changes.
    
    公理来源:公理3(内禀时间定义)
    Axiom Source: Axiom 3 (Definition of intrinsic evolutionary time)
    """
    current_step: int = 0
    effective_steps: int = 0       # 有效演化步数(状态发生变化的迭代) | Effective iteration count (only steps with state variation)
    
    def tick(self, changed: bool = True) -> None:
        """时间步进更新 | Advance intrinsic time counter"""
        self.current_step += 1
        if changed:
            self.effective_steps += 1