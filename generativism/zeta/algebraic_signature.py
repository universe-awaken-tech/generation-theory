# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。

# generativism/zeta/algebraic_signature.py
"""
Algebraic Signature Data Structure — Topological Invariants Without Eigenvalue Decomposition
代数签名数据结构 —— 不经过特征值分解的拓扑不变量

All information is derived directly from the phase closure condition of Axiom 4.
所有信息直接从公理4的相位闭合条件推导。

Axiom Source / 公理来源：Dynamic Group Theory (topological charge → group order correspondence table)
                      动态群论（拓扑荷 → 群阶数对应表）
"""

from typing import List, Dict, Set, Tuple
from dataclasses import dataclass, field
import numpy as np


@dataclass
class AlgebraicSignature:
    """
    Algebraic Signature: group structure information derived directly from
    topological charge distribution, without eigenvalue decomposition or
    spectral decomposition.
    代数签名：从拓扑荷分布直接推导的群结构信息。
    不使用特征值分解或谱分解。
    """
    
    # Topological charge distribution / 拓扑荷分布
    winding_numbers: List[float] = field(default_factory=list)
    
    # Independent generators (closed paths with integer topological charge)
    # 独立生成元（拓扑荷为整数的闭合路径）
    independent_generators: int = 0
    
    # Subgroup structure / 子群结构
    subgroup_structure: List[str] = field(default_factory=list)
    
    # Group order / 群阶数
    group_order: int = 1
    
    # Whether the group is abelian / 是否为阿贝尔群
    is_abelian: bool = True
    
    # Symmetry type (GOE/GUE/GSE) / 对称类型
    symmetry_type: str = "GOE"
    
    # Genus / 亏格
    genus: int = 0
    
    # Raw charge data / 原始数据
    raw_charges: Dict[int, float] = field(default_factory=dict)
    
    def __post_init__(self):
        """
        Automatically derive group structure from topological charge distribution.
        从拓扑荷分布自动推导群结构。
        """
        if self.winding_numbers:
            self._derive_group_structure()
    
    def _derive_group_structure(self):
        """
        Derive group structure from topological charge distribution.
        从拓扑荷分布推导群结构。
        
        No linear algebra tools are used.
        Directly applies the topological charge → group order correspondence table
        from Dynamic Group Theory:
            I = n   → Z_n
            I = 1/n → Z_n (fractional)
            I fluctuating → no stable group
        
        不使用任何线性代数工具。
        直接应用动态群论的拓扑荷 → 群阶数对应表：
            I=n    → Z_n
            I=1/n  → Z_n（分数）
            I波动  → 无稳定群
        """
        from generativism.tools import classify_group_by_topological_charge
        
        # Extract integer topological charges / 提取整数拓扑荷
        integer_charges = []
        for w in self.winding_numbers:
            if abs(w - round(w)) < 1e-6:
                integer_charges.append(int(round(w)))
        
        # Independent generators = count of unique integer charge values
        # 独立生成元 = 去重后的整数拓扑荷数量
        unique_charges = set(abs(c) for c in integer_charges if c != 0)
        self.independent_generators = len(unique_charges)
        
        # Genus / 亏格
        self.genus = sum(unique_charges) // 2 if unique_charges else 0
        
        # Subgroup structure / 子群结构
        subgroups = []
        for c in sorted(unique_charges):
            subgroups.append(classify_group_by_topological_charge(float(c)))
        self.subgroup_structure = subgroups
        
        # Group order / 群阶数
        if self.independent_generators == 0:
            self.group_order = 1
        else:
            self.group_order = max(1, int(np.prod([max(1, c) for c in unique_charges])))
        
        # Abelian判定: all independent generators are cyclic → abelian
        # 阿贝尔性判定：所有独立生成元都是循环群 → 阿贝尔
        self.is_abelian = all(
            'Z_' in s for s in self.subgroup_structure
        )
        
        # Symmetry type determination / 对称类型判定
        if self.independent_generators == 0:
            self.symmetry_type = "GOE"
        elif self.is_abelian and self.independent_generators == 1:
            self.symmetry_type = "GOE"  # self-dual / 自对偶
        elif self.is_abelian:
            self.symmetry_type = "GUE"  # heterogeneous coupling / 异质耦合
        else:
            self.symmetry_type = "GSE"  # non-trivial topology / 非平凡拓扑
    
    def to_dict(self) -> dict:
        """
        Export as dictionary / 导出为字典。
        
        Returns / 返回：
            dict: containing all signature fields / 包含所有签名字段
        """
        return {
            'independent_generators': self.independent_generators,
            'subgroup_structure': self.subgroup_structure,
            'group_order': self.group_order,
            'is_abelian': self.is_abelian,
            'symmetry_type': self.symmetry_type,
            'genus': self.genus,
        }