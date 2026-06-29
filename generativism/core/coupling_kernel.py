# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/coupling_kernel.py
"""离散耦合核 K: ℤ_q → ℤ_q
Discrete Coupling Kernel K: ℤ_q → ℤ_q
"""

from typing import Callable
import numpy as np


class CouplingKernel:
    """
    离散耦合核 K: ℤ_q → ℤ_q
    Discrete Coupling Kernel K mapping integer phase differences modulo q to integer coupling force.
    
    必须满足公理4的三条条件:
        1. K(0) = 0                    零平衡
        2. K(-Δ) = -K(Δ)              反对称性
        3. K(Δ + q/2) = -K(Δ)         半周期反对称性
    Mandatory three conditions from Axiom 4:
        1. K(0) = 0                    Zero balance condition
        2. K(-Δ) = -K(Δ)              Odd antisymmetry
        3. K(Δ + q/2) = -K(Δ)         Half-period antisymmetry
    
    使用锯齿波核的显式构造(公理篇附录A.1):
        K(Δ) = Δ,                   |Δ| < q/4
        K(Δ) = q/2 - Δ,            q/4 ≤ Δ ≤ q/2
        K(Δ) = -q/2 - Δ,          -q/2 ≤ Δ ≤ -q/4
    Explicit sawtooth kernel construction (Axiom Volume Appendix A.1):
        K(Δ) = Δ,                   |Δ| < q/4
        K(Δ) = q/2 - Δ,            q/4 ≤ Δ ≤ q/2
        K(Δ) = -q/2 - Δ,          -q/2 ≤ Δ ≤ -q/4
    
    公理来源:公理4(像素耦合)
    Axiom Source: Axiom 4 (Pixel Phase Coupling)
    """
    
    def __init__(self, q: int):
        """
        参数:
            q: 模数,必须为偶数
        Args:
            q: Discrete modulus, must be an even integer
        """
        # === 自洽性验证:q 为偶数 | Self-consistency check: modulus q must be even ===
        if q % 2 != 0:
            raise ValueError(
                f"Modulus q must be even for half-period antisymmetry (Axiom 4 Condition 3). "
                f"Odd q universes are dynamically unstable (Theorem 4.2: Even Modulus Survival Theorem). "
                f"Got q={q}"
            )
        
        self.q = q
        self.half_q = q // 2
        self.quarter_q = q // 4
        
        # === 自洽性验证:三条件在离散采样点成立 | Self-test: verify all three Axiom 4 conditions over discrete domain ===
        self._validate_axiom_conditions()
    
    def _validate_axiom_conditions(self):
        """验证公理4三条件在定义域内成立 | Validate all three Axiom 4 constraints over full discrete Δ range"""
        test_points = list(range(-self.q + 1, self.q))
        for delta in test_points:
            # 条件1:零平衡 | Condition 1: Zero balance at Δ=0
            if delta == 0:
                assert self(delta) == 0, f"Condition 1 failed at Δ=0: K(0)={self(0)}"
            # 条件2:反对称性 | Condition 2: Odd antisymmetry K(-Δ) = -K(Δ)
            assert self(-delta) == -self(delta), \
                f"Condition 2 failed at Δ={delta}: K({-delta})={self(-delta)} ≠ -K({delta})={-self(delta)}"
            # 条件3:半周期反对称性 | Condition 3: Half-period antisymmetry K(Δ + q/2) = -K(Δ)
            if self.q % 2 == 0:
                assert self(delta + self.half_q) % self.q == (-self(delta)) % self.q, \
                    f"Condition 3 failed at Δ={delta}: K({delta}+{self.half_q})={self(delta+self.half_q)} ≠ -K({delta})={-self(delta)}"
    
    def __call__(self, delta: int) -> int:
        """
        计算 K(Δ)
        Evaluate coupling kernel K(Δ) for single signed phase difference
        
        参数:
            delta: 相位差(有符号,已在模 q 范围内)
        返回:
            耦合核输出整数值
        Args:
            delta: Signed integer phase difference within modulo q range
        Returns:
            int: Coupling force value output by kernel
        """
        # 标准化到 (-q/2, q/2] | Normalize delta to symmetric interval (-q/2, q/2]
        delta = ((delta + self.half_q) % self.q) - self.half_q
        
        # 锯齿波核显式构造(公理篇附录A.1) | Explicit sawtooth piecewise definition (Axiom Appendix A.1)
        if abs(delta) < self.quarter_q:
            return delta
        elif delta >= self.quarter_q:
            return self.half_q - delta
        else:  # delta <= -self.quarter_q
            return -self.half_q - delta
    
    def apply(self, phase_diffs: np.ndarray) -> np.ndarray:
        """
        向量化应用耦合核于相位差数组
        Vectorized batch evaluation of coupling kernel over array of phase differences
        
        参数:
            phase_diffs: 相位差数组
        返回:
            逐元素计算后的 K(phase_diffs) 数组
        Args:
            phase_diffs: Numpy array of signed phase difference integers
        Returns:
            np.ndarray: Element-wise kernel evaluation result K(phase_diffs)
        """
        return np.array([self(int(d)) for d in phase_diffs], dtype=np.int32)