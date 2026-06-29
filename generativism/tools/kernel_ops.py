# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/tools/kernel_ops.py
"""耦合核运算工具集 — 公理4耦合函数全套代数校验与构造
Coupling Kernel Operation Toolkit — Full algebraic construction & validation for Axiom 4 coupling function
"""

from typing import Callable, Tuple
import numpy as np


def compute_coupling_kernel(delta: int, q: int) -> int:
    """
    锯齿耦合核显式分段公式（公理篇附录A.1标准定义）：
        K(Δ) = Δ,               |Δ| < q/4
        K(Δ) = q/2 − Δ,        q/4 ≤ Δ ≤ q/2
        K(Δ) = −q/2 − Δ,      −q/2 ≤ Δ ≤ −q/4
    
    Explicit piecewise sawtooth coupling kernel formula (Standard definition in Axiom Volume Appendix A.1):
        K(Δ) = Δ,               |Δ| < q/4
        K(Δ) = q/2 − Δ,        q/4 ≤ Δ ≤ q/2
        K(Δ) = −q/2 − Δ,      −q/2 ≤ Δ ≤ −q/4
    
    公理来源：公理4 + 公理篇附录A.1
    算法复杂度：O(1)
    Axiom Source: Axiom 4 + Axiom Volume Appendix A.1
    Computational Complexity: O(1)
    """
    half_q = q // 2
    quarter_q = q // 4
    
    # 将偏移量标准化至区间 (-q/2, q/2] | Normalize offset delta into range (-q/2, q/2]
    delta = ((delta + half_q) % q) - half_q
    
    if abs(delta) < quarter_q:
        return delta
    elif delta >= quarter_q:
        return half_q - delta
    else:
        return -half_q - delta


def compute_sawtooth_kernel(delta: int, q: int) -> int:
    """compute_coupling_kernel 函数别名，锯齿耦合核统一入口
    Alias of compute_coupling_kernel, unified entry for sawtooth coupling kernel
    """
    return compute_coupling_kernel(delta, q)


def check_half_period_antisymmetric(K: Callable[[int], int], q: int) -> bool:
    """
    全局校验半周期反对称公理4条件3：对全部偏移量满足 K(Δ + q/2) = −K(Δ)。
    Global full-domain validation of half-period antisymmetry (Axiom 4 Condition 3):
        K(Δ + q/2) = −K(Δ) holds for all offset Δ.
    
    公理来源：公理4 条件3
    算法复杂度：O(q)
    Axiom Source: Axiom 4 Condition 3
    Computational Complexity: O(q)
    """
    # 模数q必须为偶数，否则不存在半周期对称结构
    if q % 2 != 0:
        return False  # q must be even to support half-period symmetry structure
    
    half_q = q // 2
    for delta in range(-q + 1, q):
        val1 = K((delta + half_q) % q)
        val2 = -K(delta)
        if val1 != val2:
            return False
    return True


def is_half_period_antisymmetric(K: Callable[[int], int], delta: int, q: int) -> bool:
    """
    单点校验半周期反对称条件，仅验证指定偏移量Δ。
    Single-point half-period antisymmetry check, only validate given single offset Δ.
    
    公理来源：公理4 条件3
    算法复杂度：O(1)
    Axiom Source: Axiom 4 Condition 3
    Computational Complexity: O(1)
    """
    if q % 2 != 0:
        return False
    half_q = q // 2
    return K((delta + half_q) % q) == -K(delta)


def check_parity_conservation(q: int) -> bool:
    """
    偶模数前置校验：判定q为偶数。
    偶模数生存定理（公理篇 定理4.2）：奇数模数系统动力学无稳定收敛解，必然自毁。
    
    Even modulus precondition check: verify q is even integer.
    Even Modulus Survival Theorem (Axiom Volume Theorem 4.2):
        Systems with odd modulus have no stable convergent dynamics and collapse inevitably.
    
    公理来源：公理篇 Sec.4.7 + 定理4.2
    算法复杂度：O(1)
    Axiom Source: Axiom Volume Section 4.7 + Theorem 4.2
    Computational Complexity: O(1)
    """
    return q % 2 == 0


def validate_coupling_kernel(K: Callable[[int], int], q: int) -> Tuple[bool, bool, bool]:
    """
    完整校验耦合核满足公理4全部三条硬性约束：
        1. 零偏移平衡：K(0) = 0
        2. 奇偶镜像反对称：K(−Δ) = −K(Δ)
        3. 半周期全局反对称：K(Δ + q/2) = −K(Δ)
    
    Full comprehensive validation of all three mandatory Axiom 4 constraints for coupling kernel:
        1. Zero-offset balance: K(0) = 0
        2. Mirror odd symmetry: K(−Δ) = −K(Δ)
        3. Global half-period antisymmetry: K(Δ + q/2) = −K(Δ)
    
    返回三元组 (条件1结果, 条件2结果, 条件3结果)
    Return triple tuple (cond1_result, cond2_result, cond3_result)
    
    公理来源：公理4
    算法复杂度：O(q)
    Axiom Source: Axiom 4
    Computational Complexity: O(q)
    """
    # 条件1：零偏移平衡约束 | Condition 1: Zero offset equilibrium constraint
    cond1 = (K(0) == 0)
    
    # 条件2：全局镜像奇反对称 | Condition 2: Global mirror odd symmetry
    cond2 = True
    for delta in range(-q + 1, q):
        if K(-delta) != -K(delta):
            cond2 = False
            break
    
    # 条件3：半周期反对称，仅偶数模数有效 | Condition 3: Half-period antisymmetry, only valid for even q
    cond3 = check_half_period_antisymmetric(K, q) if q % 2 == 0 else False
    
    return (cond1, cond2, cond3)