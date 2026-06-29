# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/connectivity_graph.py
"""动态连通性图
Dynamic Connectivity Graph
"""

from typing import List, Set, Tuple
from dataclasses import dataclass, field
import numpy as np


@dataclass
class ConnectivityGraph:
    """
    动态连通性图
    Dynamic Connectivity Graph
    
    公理来源:动态拓扑学 定义4.2
    Axiom Source: Dynamic Topology Definition 4.2
    """
    phase_difference_matrix: np.ndarray      # 相位差矩阵 | Phase difference matrix
    path_independent_pairs: Set[Tuple[int, int]] = field(default_factory=set)
    genus: int = 0                            # 亏格 | Topological genus
    
    def is_simply_connected(self) -> bool:
        """是否单连通(所有闭合路径 I=0) | Judge simply-connected manifold (all closed cycles have topological charge I=0)"""
        return self.genus == 0