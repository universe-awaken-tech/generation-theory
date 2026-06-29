# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/pixel_network.py
"""信息像素网络 P = {π_1, ..., π_N}，无向耦合边集合 E = {(i, j, κ_{ij})}
Information pixel network P = {π_1, ..., π_N}, undirected coupling edge set E = {(i, j, κ_{ij})}
"""

from typing import List, Tuple, Dict, Set
from collections import defaultdict
import numpy as np
from .pixel import Pixel


class PixelNetwork:
    """
    信息像素网络 P = {π_1, ..., π_N}
    边集合 E = {(i, j, κ_{ij})}
    Information pixel network P = {π_1, ..., π_N}
    Edge set E = {(i, j, κ_{ij})} storing undirected coupling connections
    
    公理来源:公理1(像素存在性)+ 公理2(像素有限性)
    Axiom Source: Axiom 1 (Pixel Existence) + Axiom 2 (Finite Pixel State Space)
    """
    
    def __init__(self, pixels: List[Pixel], edges: List[Tuple[int, int, float]], q: int):
        """
        参数:
            pixels: 像素列表,N 个像素 | List of Pixel instances containing N vertices
            edges: 边列表,每个元素为 (i, j, κ_{ij}) | Edge list, each entry formatted as (i, j, coupling strength κ_{ij})
            q: 模数,必须为偶数 | Discrete modulus value, must be even integer
        Args:
            pixels: List of all pixel vertices in this network
            edges: List of undirected coupling edges with strength coefficients
            q: Global discrete modulus for all phase calculations
        """
        # === 公理2自洽性验证:状态始终有限 | Axiom 2 self-check: non-empty finite pixel set ===
        if len(pixels) == 0:
            raise ValueError("PixelNetwork must contain at least one pixel (Axiom 2: finite state)")
        
        # === 公理1自洽性验证:q 为偶数 | Axiom 1 self-check: even modulus constraint ===
        if q % 2 != 0:
            raise ValueError(f"Modulus q must be even for half-period antisymmetry (Axiom 1 + Theorem 4.2), got q={q}")
        
        self.q = q
        self.pixels = pixels
        self.N = len(pixels)
        
        # 邻接表 | Adjacency lookup table for neighbor indices
        self.adjacency: Dict[int, Set[int]] = defaultdict(set)
        # 耦合强度矩阵(稀疏存储) | Sparse storage for pairwise coupling strengths κ_{ij}
        self.kappa: Dict[Tuple[int, int], float] = {}
        
        for (i, j, kappa_val) in edges:
            if i < 0 or i >= self.N or j < 0 or j >= self.N:
                raise ValueError(f"Edge ({i},{j}) references non-existent pixel index")
            if kappa_val < 0:
                raise ValueError(f"Coupling strength κ_{{{i},{j}}} must be non-negative, got {kappa_val}")
            # 公理4:耦合强度对称性 | Axiom 4: symmetric undirected coupling rule
            self.kappa[(i, j)] = kappa_val
            self.kappa[(j, i)] = kappa_val
            self.adjacency[i].add(j)
            self.adjacency[j].add(i)
        
        # === 公理4自洽性验证:连通性(每个像素至少有一个邻居) | Axiom 4 connectivity check: no isolated vertices ===
        isolated = [i for i in range(self.N) if len(self.adjacency[i]) == 0]
        if isolated:
            raise ValueError(
                f"Pixels {isolated} have no neighbors. "
                f"Every pixel must have at least one coupling partner (Axiom 4: local coupling)"
            )
    
    def get_neighbors(self, pixel_idx: int) -> Set[int]:
        """获取像素 i 的邻居集合 N(i) | Fetch neighbor index set N(i) of target pixel i"""
        return self.adjacency[pixel_idx]
    
    def get_coupling(self, i: int, j: int) -> float:
        """获取 κ_{ij},若不存在边则返回 0 | Query coupling strength κ_{ij}, return zero if no edge exists"""
        return self.kappa.get((i, j), 0.0)
    
    def get_phase(self, i: int) -> int:
        """获取像素 i 的相位 | Read phase value φ of pixel i"""
        return self.pixels[i].phi
    
    def get_phases(self) -> np.ndarray:
        """获取所有像素的相位数组 | Export full array containing phase values of all pixels"""
        return np.array([p.phi for p in self.pixels], dtype=np.int32)
    
    def get_active_indices(self) -> List[int]:
        """获取所有活跃像素的索引 | Collect index list of all active pixels (α > 0)"""
        return [i for i, p in enumerate(self.pixels) if p.is_active]
    
    def get_active_network(self) -> "PixelNetwork":
        """提取活跃子网络(α > 0 的像素) | Extract sub-network consisting only of active pixels with α > 0"""
        active_indices = self.get_active_indices()
        if len(active_indices) == self.N:
            return self  # 全部活跃,返回自身 | All pixels active, return original network instance
        
        old_to_new = {old: new for new, old in enumerate(active_indices)}
        active_pixels = [self.pixels[i] for i in active_indices]
        active_edges = []
        for (i, j), k in self.kappa.items():
            if i in old_to_new and j in old_to_new and i < j:
                active_edges.append((old_to_new[i], old_to_new[j], k))
        
        return PixelNetwork(active_pixels, active_edges, self.q)
    
    @property
    def num_edges(self) -> int:
        """边数(无向边只计一次) | Total undirected edge count, each pair counted once only"""
        return len([k for (i, j), k in self.kappa.items() if i < j])


# ========== 单节点局部拓扑荷（推论3.17）==========
# ========== Single-node local topological charge (Corollary 3.17) ==========
def compute_local_topological_charge(pixel_network: "PixelNetwork", pixel_idx: int) -> float:
    """
    推论3.17（离散局部拓扑荷密度）
    计算单个像素节点的局部拓扑荷（微观单节点统计量）。
    Corollary 3.17 (Discrete local topological charge density)
    Calculate local topological charge for single pixel vertex (microscopic single-node statistic).
    
    与 tools 模块的8套全局 O(1) 环路拓扑荷算法不同：
        - 本函数：单像素节点局部荷，用于微观统计
        - tools O(1)系列：整条环路/网络整体拓扑荷，用于演化收敛判定
    Distinguished from 8 global O(1) cycle topological charge algorithms in tools module:
        - This function: Local charge of single pixel, for microscopic statistical analysis
        - tools O(1) routines: Global topological charge of full cycles/networks, used for convergence judgment
    
    公理来源：公理篇 推论3.17
    Axiom Source: Axiom Volume Corollary 3.17
    复杂度：O(|E|)
    Complexity: O(|E|) linear in total edge count
    
    Args:
        pixel_network: PixelNetwork 拓扑网络实例 | PixelNetwork topology instance
        pixel_idx: 目标像素下标（0 ≤ pixel_idx < N）| Target pixel index (0 ≤ pixel_idx < N)
    
    Returns:
        float: 节点局部拓扑荷 ρ_I(pixel_idx) = (φ_i · Σκ) / q
               若 pixel_idx 越界则返回 0.0
        float: Local vertex topological charge ρ_I(pixel_idx) = (φ_i · Σκ) / q
               Returns 0.0 if input pixel index out of valid range
    """
    if not (0 <= pixel_idx < pixel_network.N):
        return 0.0
    
    pix = pixel_network.pixels[pixel_idx]
    total_couple = 0.0
    
    # 遍历kappa字典，累加该节点所有邻边耦合强度 | Iterate coupling storage to sum all adjacent edge strengths
    for (u, v), w in pixel_network.kappa.items():
        if u == pixel_idx or v == pixel_idx:
            total_couple += w
    
    # 局部拓扑荷标准公式：ρ_I = (φ · Σκ) / q | Standard local charge formula: ρ_I = (φ · sum of adjacent κ) / q
    return (pix.phi * total_couple) / pixel_network.q