# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/composite/cross_coupling.py
"""交叉耦合结构--多路径间的相互作用
Cross coupling structure -- Interaction between multiple closed paths
"""

from typing import Dict, Tuple, Optional
import numpy as np


class CrossCoupling:
    """
    交叉耦合:定义不同闭合路径之间的耦合关系.
    Cross Coupling: Define coupling relations between distinct closed cycles.
    
    在多路径网络中,一条路径的相位演化会影响另一条路径的闭合条件.
    交叉耦合强度 κ_{ab} 由公理4的耦合核在两分量间的推广决定.
    In multi-path composite networks, phase evolution of one cycle affects closure conditions of another cycle.
    Cross coupling strength κ_{ab} is derived from generalized Axiom 4 coupling kernel over two components.
    
    公理来源:非阿贝尔涌现 定理3.1(交叉耦合核 K_{ab})
    Axiom Source: Non-Abelian Emergence Theorem 3.1 (Cross-coupling kernel K_{ab})
    """
    
    def __init__(self):
        # 交叉耦合强度矩阵:κ_{ab} >= 0 | Cross coupling strength storage: κ_{ab} >= 0
        self._couplings: Dict[Tuple[int, int], float] = {}
        # 耦合类型标记 | Coupling type identifier storage
        self._coupling_types: Dict[Tuple[int, int], str] = {}
    
    def set_coupling(self, path_a: int, path_b: int, strength: float, coupling_type: str = "symmetric") -> None:
        """
        设置两个路径之间的交叉耦合强度.
        Assign cross coupling strength between two independent cycles.
        
        参数:
            path_a: 路径 A 的索引 | Index of cycle A
            path_b: 路径 B 的索引 | Index of cycle B
            strength: 耦合强度(必须非负) | Coupling strength (non-negative per Axiom 4)
            coupling_type: 耦合类型 ('symmetric', 'asymmetric', 'sequential') | Coupling category
        Args:
            path_a: Index of the first target cycle
            path_b: Index of the second target cycle
            strength: Non-negative coupling coefficient κ_{ab}
            coupling_type: Coupling mode: 'symmetric' / 'asymmetric' / 'sequential'
        """
        if strength < 0:
            raise ValueError(
                f"Cross-coupling strength must be non-negative (Axiom 4), got {strength}"
            )
        
        key = (min(path_a, path_b), max(path_a, path_b))
        self._couplings[key] = strength
        self._coupling_types[key] = coupling_type
    
    def get_coupling(self, path_a: int, path_b: int) -> float:
        """获取两个路径之间的交叉耦合强度 | Query cross coupling strength between two cycles"""
        key = (min(path_a, path_b), max(path_a, path_b))
        return self._couplings.get(key, 0.0)
    
    def get_all_couplings(self) -> Dict[Tuple[int, int], float]:
        """获取所有交叉耦合关系 | Fetch complete mapping of all cross-coupling pairs"""
        return dict(self._couplings)
    
    @property
    def num_couplings(self) -> int:
        """交叉耦合对的数量 | Total count of cross-coupled cycle pairs"""
        return len(self._couplings)
    
    def is_fully_coupled(self, num_paths: int) -> bool:
        """是否所有路径对之间都存在交叉耦合 | Check if every pair of cycles has defined cross coupling"""
        expected = num_paths * (num_paths - 1) // 2
        return self.num_couplings == expected
    
    def get_coupling_matrix(self, num_paths: int) -> np.ndarray:
        """
        导出交叉耦合矩阵(仅用于显示,不用于特征值计算).
        Export symmetric cross-coupling matrix (for visualization only, not eigenvalue computation).
        
        返回:
            κ_matrix: shape (num_paths, num_paths),对角线为0
        Returns:
            np.ndarray: κ matrix with shape (num_paths, num_paths), diagonal entries equal to zero
        """
        matrix = np.zeros((num_paths, num_paths))
        for (a, b), strength in self._couplings.items():
            matrix[a, b] = strength
            matrix[b, a] = strength
        return matrix