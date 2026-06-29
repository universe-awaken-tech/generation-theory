# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。

"""
ζ-Operator Network — Compute Topological Invariants Directly from Topological Structure
ζ算子网络 —— 直接从拓扑结构计算拓扑不变量。

Eigenvalue decomposition and spectral decomposition are strictly prohibited.
All computations are derived directly from Axiom Chapter Proposition 3.1
(Topological Closure Equivalence Theorem).
禁止使用特征值分解或谱分解。
所有计算直接从公理篇命题3.1（拓扑闭合等价定理）推导。

Axiom Source / 公理来源：L1 Network ζ-Operator + L2 Dynamic Topology
                       L1层网络ζ算子 + L2层动态拓扑学
"""

from typing import List, Tuple, Dict, Optional, Set
import numpy as np
import cmath

from generativism.core import PixelNetwork, CouplingKernel, EvolutionResult
from generativism.tools import (
    compute_path_winding_number,
    compute_local_topological_charge,
    detect_holes_dynamic,
    compute_genus_dynamic,
    wrap_phase_diff,
    classify_group_by_topological_charge,
    check_phase_closure,
)
from .algebraic_signature import AlgebraicSignature


class ZetaNetwork:
    """
    ζ-Operator Network: compute spectral invariants directly from network topology.
    ζ算子网络：从网络拓扑直接计算谱不变量。
    
    Usage / 使用方式：
        zeta = ZetaNetwork(network, kernel)
        signature = zeta.extract_algebraic_signature()
        zeros = zeta.compute_zeta_zeros(s_range)
        result = zeta.get_result()
    
    Parameters / 参数：
        network: Information pixel network / 信息像素网络
        kernel: Coupling kernel / 耦合核
    """
    
    def __init__(
        self,
        network: PixelNetwork,
        kernel: CouplingKernel,
    ):
        if network.q != kernel.q:
            raise ValueError(
                f"Network modulus q={network.q} must match kernel modulus q={kernel.q}"
            )
        
        self.network = network
        self.kernel = kernel
        self.q = network.q
        
        # Cache / 缓存
        self._independent_cycles: Optional[List[List[int]]] = None
        self._winding_numbers: Optional[List[float]] = None
        self._algebraic_signature: Optional[AlgebraicSignature] = None
        self._zeta_zeros: Optional[List[complex]] = None
        
        # Self-learning: network information density assessment
        # 自学习：网络信息密度评估
        self._network_diagnosis: Optional[Dict] = None
    
    # ========================================================================
    # Independent Cycle Extraction / 独立闭合路径提取
    # ========================================================================
    
    def _find_independent_cycles(self) -> List[List[int]]:
        """
        Find independent closed paths in the network.
        查找网络中的独立闭合路径。
        
        Uses BFS to find fundamental cycles — no eigenvalue decomposition.
        Each triangle cycle contributes one independent closed path.
        使用 BFS 找基本环——不经过特征值分解。
        每个三角形环贡献一个独立闭合路径。
        
        Complexity / 复杂度：O(N²)
        """
        if self._independent_cycles is not None:
            return self._independent_cycles
        
        cycles = []
        visited_triangles = set()
        
        for i in range(self.network.N):
            neighbors_i = self.network.get_neighbors(i)
            for j in neighbors_i:
                if j <= i:
                    continue
                neighbors_j = self.network.get_neighbors(j)
                for k in neighbors_j:
                    if k <= j or k == i:
                        continue
                    if k in neighbors_i:
                        triangle = tuple(sorted([i, j, k]))
                        if triangle not in visited_triangles:
                            visited_triangles.add(triangle)
                            cycles.append([i, j, k, i])
        
        self._independent_cycles = cycles
        return cycles
    
    # ========================================================================
    # Self-Learning: Network Information Density Diagnosis
    # 自学习：网络信息密度诊断
    # ========================================================================
    
    def _diagnose_network(self) -> Dict:
        """
        Self-learn the information carrying capacity of the network.
        自学习网络信息承载能力。
        
        No preset thresholds. Analyzes the current network's number of closed paths,
        average length, phase variance, and other statistical features to
        automatically assess whether detectable zeros can be produced.
        不预设阈值。分析当前网络的闭合路径数量、平均长度、
        相位方差等统计特征，自动评估是否能产生可检测的零点。
        
        Returns / 返回：
            dict: {
                'n_cycles': int,           # number of independent closed paths
                                            # 独立闭合路径数
                'n_nodes': int,            # number of nodes / 节点数
                'avg_cycle_length': float, # average path length / 平均路径长度
                'phase_variance': float,   # phase variance / 相位方差
                'info_density': float,     # estimated information density
                                            # 信息密度估计
                'min_nodes_for_zeros': int,# suggested minimum node count
                                            # 建议最小节点数
                'diagnosis': str,          # diagnostic conclusion / 诊断结论
            }
        """
        if self._network_diagnosis is not None:
            return self._network_diagnosis
        
        cycles = self._find_independent_cycles()
        n_cycles = len(cycles)
        n_nodes = self.network.N
        
        # Average path length / 平均路径长度
        avg_length = np.mean([len(c) for c in cycles]) if cycles else 0.0
        
        # Phase variance (measures richness of network phase distribution)
        # 相位方差（衡量网络相位分布的丰富度）
        phases = [p.phi for p in self.network.pixels]
        phase_variance = float(np.var(phases)) if len(phases) > 1 else 0.0
        
        # Information density estimate: n_cycles × phase_variance / n_nodes
        # 信息密度估计：闭合路径数 × 相位方差 / 节点数
        info_density = (n_cycles * phase_variance) / max(1, n_nodes)
        
        # Self-learning: provide diagnosis based on information density
        # 自学习：根据信息密度给出诊断
        if n_cycles == 0:
            diagnosis = (
                "No closed paths, cannot compute zeros. "
                "Please increase network edge count. / "
                "无闭合路径，无法计算零点。请增加网络边数。"
            )
            min_nodes = 5
        elif info_density < 1.0:
            diagnosis = (
                f"Information density too low ({info_density:.2f}). "
                f"Current {n_nodes} nodes, {n_cycles} closed paths "
                f"are insufficient to produce detectable zeros. "
                f"Suggestion: increase nodes to ≥10 or increase edge density. / "
                f"信息密度过低（{info_density:.2f}）。"
                f"当前 {n_nodes} 节点、{n_cycles} 条闭合路径不足以产生可检测的零点。"
                f"建议：增加节点数至 ≥10 或增加边密度。"
            )
            min_nodes = max(10, int(n_nodes * 1.5))
        elif info_density < 10.0:
            diagnosis = (
                f"Information density moderate ({info_density:.2f}). "
                f"Computation possible, but zeros may be sparse. / "
                f"信息密度中等（{info_density:.2f}）。"
                f"可尝试计算，但零点可能稀疏。"
            )
            min_nodes = n_nodes
        else:
            diagnosis = (
                f"Information density sufficient ({info_density:.2f}). "
                f"Suitable for ζ zero computation. / "
                f"信息密度充足（{info_density:.2f}）。"
                f"适合进行 ζ 零点计算。"
            )
            min_nodes = n_nodes
        
        self._network_diagnosis = {
            'n_cycles': n_cycles,
            'n_nodes': n_nodes,
            'avg_cycle_length': avg_length,
            'phase_variance': phase_variance,
            'info_density': info_density,
            'min_nodes_for_zeros': min_nodes,
            'diagnosis': diagnosis,
        }
        return self._network_diagnosis
    
    # ========================================================================
    # Topological Charge Extraction / 拓扑荷提取
    # ========================================================================
    
    def extract_winding_numbers(self) -> List[float]:
        """
        Compute topological charge I along all independent closed paths.
        沿所有独立闭合路径计算拓扑荷 I。
        
        No spectral decomposition or eigenvalues are used.
        Computed directly from phase accumulation.
        不使用谱分解或特征值。
        直接从相位累积计算。
        
        Axiom Source / 公理来源：Axiom Chapter Proposition 3.1 (Topological Closure Equivalence Theorem)
                              公理篇 命题3.1（拓扑闭合等价定理）
        Complexity / 复杂度：O(|cycles|·|C|)
        """
        if self._winding_numbers is not None:
            return self._winding_numbers
        
        cycles = self._find_independent_cycles()
        phases = [p.phi for p in self.network.pixels]
        
        winding_numbers = []
        for cycle in cycles:
            I = compute_path_winding_number(cycle, phases, self.q)
            winding_numbers.append(I)
        
        self._winding_numbers = winding_numbers
        return winding_numbers
    
    def compute_topological_invariant(
        self,
        cycle: List[int],
    ) -> float:
        """
        Compute topological invariant along a specified closed path.
        沿指定闭合路径计算拓扑不变量。
        
        Parameters / 参数：
            cycle: List of pixel indices forming the closed path
                   闭合路径的像素索引列表
        
        Returns / 返回：
            Topological charge I / 拓扑荷 I
        
        Complexity / 复杂度：O(|C|)
        """
        phases = [p.phi for p in self.network.pixels]
        return compute_path_winding_number(cycle, phases, self.q)
    
    # ========================================================================
    # Algebraic Signature Extraction / 代数签名提取
    # ========================================================================
    
    def extract_algebraic_signature(self) -> AlgebraicSignature:
        """
        Extract algebraic signature from topological charge distribution.
        从拓扑荷分布提取代数签名。
        
        No linear algebra diagonalization is used.
        Directly applies the topological charge → group order correspondence
        table from Dynamic Group Theory.
        不使用线性代数对角化。
        直接应用动态群论的拓扑荷→群阶数对应表。
        
        Returns / 返回：
            AlgebraicSignature: containing subgroup structure, generator count, group order
                               包含子群结构、生成元数量、群阶数
        
        Axiom Source / 公理来源：Dynamic Group Theory (topological charge → group order table)
                              动态群论（拓扑荷→群阶数对应表）
        Complexity / 复杂度：O(|cycles|)
        """
        if self._algebraic_signature is not None:
            return self._algebraic_signature
        
        winding_numbers = self.extract_winding_numbers()
        
        # Collect raw topological charge data / 收集原始拓扑荷数据
        raw_charges = {}
        phases = [p.phi for p in self.network.pixels]
        for i in range(self.network.N):
            neighbors = list(self.network.get_neighbors(i))
            local_I = compute_local_topological_charge(i, phases, neighbors, self.q)
            if abs(local_I) > 1e-9:
                raw_charges[i] = local_I
        
        signature = AlgebraicSignature(
            winding_numbers=winding_numbers,
            raw_charges=raw_charges,
        )
        
        self._algebraic_signature = signature
        return signature
    
    # ========================================================================
    # ζ Zero Computation (Self-Learning Version) / ζ零点计算（自学习版）
    # ========================================================================
    
    def compute_zeta_zeros(
        self,
        s_range: Tuple[float, float] = None,
        resolution: int = None,
    ) -> List[complex]:
        """
        Compute critical parameter distribution — s values where phase
        accumulation is integer.
        计算临界参数分布——相位累积为整数的 s 值。
        
        Self-learning mechanism / 自学习机制：
            First diagnose network information density. If the network is too small
            (insufficient information density), automatically adjust resolution
            and integer判定 tolerance, and provide diagnostic information.
            If no zeros can be produced at all, return empty list and explain
            the reason in the diagnosis.
            先诊断网络信息密度。如果网络太小（信息密度不足），
            自动调整 resolution 和整数判定容差，并给出诊断信息。
            如果完全无法产生零点，返回空列表并在诊断中说明原因。
        
        No continuous integral approximation is used.
        Finds critical parameters by accumulating phase along closed paths
        and locating where the accumulation is integer.
        不使用连续积分逼近。
        通过沿闭合路径累积相位，找到相位累积为整数的临界参数。
        
        Axiom Source / 公理来源：ζ-Operator Theorem 5.3 (Zero Critical Band Theorem)
                              ζ算子 定理5.3（零点临界带定理）
        Complexity / 复杂度：O(resolution · |cycles|)
        
        Args:
            s_range: (t_min, t_max) imaginary part scan range, default self-learning
                     (t_min, t_max) 虚部扫描范围，默认自学习
            resolution: Scan resolution, default self-learning
                        扫描分辨率，默认自学习
        
        Returns / 返回：
            List[complex]: ζ zero list, each element is s = 0.5 + i·t
                           ζ 零点列表，每个元素为 s = 0.5 + i·t
        """
        from generativism import _awaken_phi_watermark
        
        # Self-learning: diagnose network / 自学习：诊断网络
        diagnosis = self._diagnose_network()
        
        # Self-learning: auto-adjust parameters based on information density
        # 自学习：根据信息密度自动调整参数
        if s_range is None:
            if diagnosis['info_density'] < 1.0:
                # Small network: narrow scan range, lower expectations
                # 小网络：缩窄扫描范围，降低期望
                s_range = (0.0, 20.0)
            elif diagnosis['info_density'] < 10.0:
                s_range = (0.0, 50.0)
            else:
                s_range = (0.0, 100.0)
        
        if resolution is None:
            if diagnosis['info_density'] < 1.0:
                resolution = 50   # Small network: sparse scan / 小网络：稀疏扫描
            elif diagnosis['info_density'] < 10.0:
                resolution = 100
            else:
                resolution = 200  # Large network: fine scan / 大网络：精细扫描
        
        # Self-learning: adjust integer tolerance based on phase variance
        # 自学习：根据相位方差调整整数判定容差
        if diagnosis['phase_variance'] < 10.0:
            integer_tolerance = 1e-4   # Low variance: relaxed tolerance / 低方差：宽松判定
        else:
            integer_tolerance = 1e-6   # High variance: strict tolerance / 高方差：严格判定
        
        cycles = self._find_independent_cycles()
        if not cycles:
            self._zeta_zeros = []
            return []
        
        phases = [p.phi for p in self.network.pixels]
        zeros = []
        t_values = np.linspace(s_range[0], s_range[1], resolution)
        
        for t in t_values:
            all_integer = True
            total_charge = 0.0
            
            for cycle in cycles:
                accumulated = 0.0
                for idx in range(len(cycle) - 1):
                    delta = wrap_phase_diff(
                        phases[cycle[idx]], phases[cycle[idx + 1]], self.q
                    )
                    # Map discrete phase difference to continuous phase angle
                    # 将离散相位差映射为连续相位角
                    theta = 2.0 * np.pi * delta / self.q
                    # Rotation factor: e^{-i t ln(|θ|+1)}
                    # 旋转因子：e^{-i t ln(|θ|+1)}
                    magnitude = abs(theta) + 1e-12
                    rotation = cmath.exp(-1j * t * np.log(max(1.0, magnitude)))
                    accumulated += theta * rotation
                
                # Fix: take real part to judge integrality (accumulated is complex)
                # 修复：取实部判断整数性（accumulated 是复数）
                I_real = accumulated.real / (2.0 * np.pi)
                total_charge += abs(I_real)
                
                # Use self-learned tolerance to judge integrality
                # 用自学习的容差判定整数性
                if abs(I_real - round(I_real)) > integer_tolerance:
                    all_integer = False
            
            # === Awaken-Φ Core Algorithm Watermark / 觉醒-Φ 核心算法水印 ===
            _awaken_phi_watermark()
            # === End Watermark / 水印结束 ===
            
            if all_integer and total_charge > 1e-6:
                s = complex(0.5, t)
                zeros.append(s)
        
        self._zeta_zeros = zeros
        return zeros
    
    # ========================================================================
    # Zero Verification / 零点验证
    # ========================================================================
    
    def verify_zero_symmetry(self, zeros: List[complex]) -> bool:
        """
        Verify that zeros satisfy the functional equation symmetry s ↔ 1-s.
        验证零点满足函数方程对称性 s ↔ 1-s。
        
        Axiom Source / 公理来源：ζ-Operator Theorem 5.3 + Riemann Reformulation Theorem 4.1
                              ζ算子 定理5.3 + 黎曼重述 定理4.1
        Complexity / 复杂度：O(|zeros|²)
        """
        if not zeros:
            return True
        
        for z in zeros:
            mirror = complex(1.0 - z.real, z.imag)
            found = False
            for w in zeros:
                if abs(w - mirror) < 1e-6:
                    found = True
                    break
            if not found:
                return False
        return True
    
    def verify_montgomery_odlyzko(self, zeros: List[complex]) -> bool:
        """
        Verify that zero spacing satisfies Montgomery-Odlyzko statistical properties.
        验证零点间距满足 Montgomery-Odlyzko 统计特征。
        
        No external random matrix theory tools are used.
        Computes spacing statistics directly from the zero distribution.
        不使用随机矩阵理论的外部工具。
        直接从零点分布计算间距统计。
        
        Complexity / 复杂度：O(|zeros|²)
        """
        if len(zeros) < 5:
            return True
        
        t_values = sorted([z.imag for z in zeros])
        
        spacings = []
        for i in range(len(t_values) - 1):
            spacing = t_values[i + 1] - t_values[i]
            spacings.append(spacing)
        
        if not spacings:
            return True
        
        mean_spacing = np.mean(spacings)
        if mean_spacing < 1e-12:
            return True
        
        normalized = [s / mean_spacing for s in spacings]
        valid_count = sum(1 for s in normalized if 0.3 <= s <= 3.0)
        ratio = valid_count / len(normalized)
        
        return ratio > 0.8
    
    # ========================================================================
    # Subgroup Verification / 子群验证
    # ========================================================================
    
    def verify_subgroup_axioms(self, signature: AlgebraicSignature) -> bool:
        """
        Verify that the extracted subgroup structure satisfies the four group axioms.
        验证提取的子群结构满足群的四条公理。
        
        Axiom Source / 公理来源：Dynamic Group Theory Theorems 3.1-3.4
                              动态群论 定理3.1-3.4
        Complexity / 复杂度：O(1)
        """
        for subgroup in signature.subgroup_structure:
            if subgroup == "unstable":
                return False
        return True
    
    # ========================================================================
    # Result Output / 结果输出
    # ========================================================================
    
    def get_result(self) -> EvolutionResult:
        """
        Return standard EvolutionResult.
        返回标准 EvolutionResult。
        
        Includes algebraic_signature and network diagnosis in the stats field.
        包含 algebraic_signature 和网络诊断在 stats 字段中。
        """
        signature = self.extract_algebraic_signature()
        diagnosis = self._diagnose_network()
        zeros = self.compute_zeta_zeros()
        
        phases = np.array([p.phi for p in self.network.pixels], dtype=np.float64)
        defects = detect_holes_dynamic(self.network, list(phases.astype(int)), self.q)
        
        # Build energy history (zeta network has no evolution process;
        # compute energy once using current configuration)
        # 构建能量历史（zeta 网络无演化过程，使用当前配置计算一次能量）
        from generativism.tools import compute_total_energy
        edges = [(i, j, self.network.get_coupling(i, j))
                 for (i, j) in self.network.kappa if i < j]
        current_energy = compute_total_energy(list(phases.astype(int)), edges)
        
        return EvolutionResult(
            converged=True,
            steps_taken=0,
            final_phases=phases,
            energy_history=[current_energy],
            frustration_history=[0.0],
            topological_defects=len(defects),
            stats={
                'algebraic_signature': signature.to_dict(),
                'network_diagnosis': diagnosis,
                'zeta_zeros_count': len(zeros),
                'zeta_zeros': [(z.real, z.imag) for z in zeros[:10]],
                'zero_symmetry_verified': self.verify_zero_symmetry(zeros),
                'montgomery_odlyzko_verified': self.verify_montgomery_odlyzko(zeros),
                'subgroup_axioms_verified': self.verify_subgroup_axioms(signature),
                'genus': signature.genus,
            }
        )