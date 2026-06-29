# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/pixel.py
"""信息像素六维状态向量 π = (φ, τ, α, b, g, ρ) ∈ ℤ_q^6
Six-dimensional state vector of information pixel π = (φ, τ, α, b, g, ρ) ∈ ℤ_q^6
"""

from typing import NamedTuple


class Pixel(NamedTuple):
    """
    信息像素的六维状态向量 π = (φ, τ, α, b, g, ρ) ∈ ℤ_q^6
    Six-dimensional state vector of information pixel π = (φ, τ, α, b, g, ρ) ∈ ℤ_q^6
    
    分层结构(公理1):
        核心层(驱动演化):φ(相位),τ(内禀时间索引)
        活性层(淘汰筛选):α(活跃度),α=0 -> 退耦态
        调制层(涌现结构):b(慢变量),g(快变量),ρ(空间范围)
    Layered structure (Axiom 1):
        Core layer (evolution driving): φ (phase), τ (intrinsic time index)
        Activity layer (pruning filter): α (activity level), α=0 means decoupled state
        Modulation layer (emergent structure): b (slow variable), g (fast variable), ρ (spatial range)
    """
    phi: int      # 相位 ∈ [0, q-1] | Phase value ∈ [0, q-1]
    tau: int      # 内禀时间索引,记录有效演化步数 | Intrinsic time index, records valid evolution steps
    alpha: int    # 活跃度,0 = 退耦态 | Activity level, zero value represents decoupled state
    b: int        # 慢变量,调制耦合强度匹配条件 | Slow variable, modulates coupling strength matching criteria
    g: int        # 快变量,快速振荡内部自由度 | Fast variable, internal fast oscillation degree of freedom
    rho: int      # 空间范围,编码有效邻域度 | Spatial range parameter, encodes effective neighborhood radius
    
    @property
    def is_active(self) -> bool:
        """像素是否处于活跃态(α > 0) | Judge if pixel stays in active state (α > 0)"""
        return self.alpha > 0
    
    @property
    def is_decoupled(self) -> bool:
        """像素是否退耦(α = 0) | Judge if pixel enters fully decoupled state (α = 0)"""
        return self.alpha == 0