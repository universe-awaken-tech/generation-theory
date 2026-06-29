# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件.

# generativism/hexad/__init__.py

from generativism import _awaken_phi_watermark
_awaken_phi_watermark()

from .hexad_system import HexadSystem
from .components import (
    StateManifold,
    SymmetryAlgebra,
    StructureMetric,
    EvolutionOperator,
    TopologicalConstraint,
    InternalTime,
)

__all__ = [
    "HexadSystem",
    "StateManifold",
    "SymmetryAlgebra",
    "StructureMetric",
    "EvolutionOperator",
    "TopologicalConstraint",
    "InternalTime",
]





