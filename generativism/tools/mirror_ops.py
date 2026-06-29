# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/tools/mirror_ops.py
"""镜像构型变换工具集 — Z₂对称群实现大相位区间向稳定小相位区间映射
Mirror Configuration Transformation Toolkit — Z₂ symmetry group mapping from large unstable phase region to stable small phase region
"""

from typing import List
import numpy as np


def compute_mirror_configuration(phase_diffs: List[float]) -> List[float]:
    """
    Z₂对称镜像构型映射：将大相位区间折叠至稳定小相位区间。
    变换规则：Δ'_k = Δ_k ∓ π，由结构保持群 Z₂ 群作用生成。
    
    Z₂ mirror configuration mapping: Fold large phase sectors into stable small phase region.
    Transformation rule: Δ'_k = Δ_k ∓ π, generated via group action of structure-preserving Z₂.
    
    公理来源：时变乐和 附录A
    算法复杂度：O(|C|)，|C|为相位差数量
    Axiom Source: Time-Variant Holonomy Appendix A
    Computational Complexity: O(|C|), |C| = number of phase difference entries
    """
    mirror = []
    for delta in phase_diffs:
        # 正半大相位区 减π折叠 | Subtract π for positive large phase sector
        if delta >= np.pi / 2:
            mirror.append(delta - np.pi)
        # 负半大相位区 加π折叠 | Add π for negative large phase sector
        elif delta <= -np.pi / 2:
            mirror.append(delta + np.pi)
        # 小相位稳定区保持不变 | Keep small stable phase region unchanged
        else:
            mirror.append(delta)
    return mirror


def verify_large_phase_instability(
    phase_diffs: List[float], kappa: List[float]
) -> bool:
    """
    大相位区动力学不稳定性校验：原始相位构型总能量大于等于镜像稳定构型能量。
    能量公式：E = Σ κ·(1−cosΔ)
    
    Large phase region dynamical instability verification: Total energy of original phase configuration
    is greater or equal to energy of mirrored stable configuration.
    Energy functional: E = Σ κ·(1−cosΔ)
    
    公理来源：时变乐和 定理4.1(c)
    算法复杂度：O(|C|)
    Axiom Source: Time-Variant Holonomy Theorem 4.1 (c)
    Computational Complexity: O(|C|)
    """
    # 生成镜像稳定相位构型 | Generate mirrored stable phase configuration
    mirror = compute_mirror_configuration(phase_diffs)
    
    # 原始构型总能量 | Total energy of original unstable phase layout
    energy_original = sum(k * (1 - np.cos(d)) for k, d in zip(kappa, phase_diffs))
    # 镜像折叠后稳定构型总能量 | Total energy of folded stable mirror layout
    energy_mirror = sum(k * (1 - np.cos(m)) for k, m in zip(kappa, mirror))
    
    # 原始能量≥镜像能量 → 大相位区存在不稳定性
    return energy_original >= energy_mirror