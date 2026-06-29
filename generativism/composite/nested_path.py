# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/composite/nested_path.py
"""嵌套路径结构--多层闭合路径的层次关系
Nested path structure -- Hierarchical relation of multi-layer closed cycles
"""

from typing import List, Optional
import numpy as np


class NestedPath:
    """
    嵌套路径:外层路径包含内层路径的层次结构.
    Nested Path: Hierarchical structure where an outer cycle encloses an inner cycle.
    
    拓扑约束:外层拓扑荷 = 内层拓扑荷 × 嵌套深度.
    这是公理4相位闭合条件在嵌套结构上的自然推广.
    Topological constraint: Outer topological charge = Inner topological charge × nesting depth.
    This is a natural generalization of Axiom 4 phase closure condition for nested topology.
    
    公理来源:公理篇 命题3.1 + 动态拓扑学 亏格定义
    Axiom source: Axiom Volume Proposition 3.1 + Dynamic Topology Genus Definition
    """
    
    def __init__(
        self,
        outer_cycle: List[int],
        inner_cycle: List[int],
        nesting_depth: int = 1,
    ):
        """
        参数:
            outer_cycle: 外层闭合路径的像素索引列表 | Pixel index list of outer closed cycle
            inner_cycle: 内层闭合路径的像素索引列表 | Pixel index list of inner closed cycle
            nesting_depth: 嵌套深度(外层绕内层的圈数) | Nesting depth (number of wraps of outer cycle around inner cycle)
        Args:
            outer_cycle: List of pixel indices forming the outer closed loop
            inner_cycle: List of pixel indices forming the inner closed loop
            nesting_depth: Positive integer representing wrap count of outer cycle around inner cycle
        """
        if nesting_depth <= 0:
            raise ValueError(f"Nesting depth must be positive, got {nesting_depth}")
        
        # 验证:内层路径的像素必须是外层路径像素的子集 | Validation: All inner pixels must exist in outer cycle
        inner_set = set(inner_cycle)
        outer_set = set(outer_cycle)
        if not inner_set.issubset(outer_set):
            raise ValueError(
                "Inner cycle pixels must be a subset of outer cycle pixels. "
                f"Inner has {len(inner_set - outer_set)} pixels not in outer cycle."
            )
        
        self.outer_cycle = outer_cycle
        self.inner_cycle = inner_cycle
        self.nesting_depth = nesting_depth
        
        # 存储计算结果 | Cache calculated topological charge values
        self._outer_charge: Optional[float] = None
        self._inner_charge: Optional[float] = None
    
    def set_charges(self, outer_I: float, inner_I: float) -> None:
        """
        设置内外层拓扑荷,并自动验证嵌套关系.
        Assign topological charges for outer and inner cycles, ready for nesting constraint verification.
        
        参数:
            outer_I: 外层路径拓扑荷 | Topological charge of outer cycle
            inner_I: 内层路径拓扑荷 | Topological charge of inner cycle
        Args:
            outer_I: Winding number (topological charge) of outer closed path
            inner_I: Winding number (topological charge) of inner closed path
        """
        self._outer_charge = outer_I
        self._inner_charge = inner_I
    
    def verify_nesting_relation(self, tolerance: float = 1e-6) -> bool:
        """
        验证嵌套关系:外层拓扑荷 = 内层拓扑荷 × 嵌套深度.
        Verify the core nesting topological constraint: Outer charge = Inner charge × nesting depth.
        
        公理来源:拓扑-代数 Sec.4.4(多重缠绕洞的拓扑约束)
        Axiom source: Topology-Algebra Section 4.4 (Topological constraint for multi-winding holes)
        """
        if self._outer_charge is None or self._inner_charge is None:
            raise RuntimeError("Charges must be set before verification. Call set_charges() first.")
        
        expected = self._inner_charge * self.nesting_depth
        return abs(self._outer_charge - expected) < tolerance
    
    @property
    def outer_charge(self) -> Optional[float]:
        """外层路径拓扑荷 | Topological charge of outer cycle"""
        return self._outer_charge
    
    @property
    def inner_charge(self) -> Optional[float]:
        """内层路径拓扑荷 | Topological charge of inner cycle"""
        return self._inner_charge