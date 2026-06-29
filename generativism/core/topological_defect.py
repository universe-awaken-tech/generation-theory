# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/topological_defect.py
"""拓扑缺陷（孔洞）：相位无法闭合的局部区域
Topological Defect (Hole): Local region where phase closure condition cannot be satisfied
"""

from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class TopologicalDefect:
    """
    拓扑缺陷(洞)--相位无法闭合的区域
    Topological Defect (Hole) -- Local region violating global phase closure
    
    公理来源:动态拓扑学 定义3.2
    Axiom Source: Dynamic Topology Definition 3.2
    """
    position: Tuple[float, float]    # 缺陷位置(在相位场中的坐标) | Spatial coordinate of defect inside phase field
    charge: int                       # 拓扑荷 |I|,非零 | Absolute topological charge |I|, must be non-zero
    boundary_cycle: List[int]         # 环绕缺陷的闭合路径 | Closed cycle path enclosing this defect hole
    
    def __post_init__(self):
        """实例后置校验：拓扑缺陷拓扑荷不能为0 | Post-initialization validation: topological charge cannot be zero for genuine defects"""
        if self.charge == 0:
            raise ValueError("Topological defect must have non-zero charge (I ≠ 0)")