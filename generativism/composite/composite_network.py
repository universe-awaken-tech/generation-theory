# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/composite/composite_network.py
"""
复合拓扑网络 -- 多路径嵌套、交叉耦合、链式耦合的协同闭合.
Composite Topology Network -- Coordinated closure for nested paths, cross coupling and chain coupling.

处理复合拓扑问题,所有独立路径必须同时满足相位闭合条件.
交叉耦合由公理4在多分量上的推广决定.
Solve composite topology problems; all independent paths must satisfy phase closure simultaneously.
Cross coupling is derived from generalized Axiom 4 over multi-component systems.

公理来源:L3层非阿贝尔涌现 + L4层六元组计算
Axiom source: L3 Non-Abelian Emergence + L4 Hexad Computation
"""

from typing import List, Tuple, Dict, Optional, Callable
import numpy as np

from generativism.core import PixelNetwork, CouplingKernel, EvolutionResult
from generativism.tools import (
    compute_path_winding_number,
    compute_frustration_index,
    compute_isoperimetric_uniformity,
    detect_holes_dynamic,
    compute_local_topological_charge,
    wrap_phase_diff,
    check_phase_closure,
    classify_topological_state,
)
from generativism.hexad import HexadSystem
from generativism.hexad.components import (
    StateManifold, SymmetryAlgebra, StructureMetric,
    EvolutionOperator, TopologicalConstraint, InternalTime,
)
from .cross_coupling import CrossCoupling
from .nested_path import NestedPath


class CompositeNetwork:
    """
    复合拓扑网络:多路径协同演化引擎.
    Composite Topology Network: Multi-path coordinated evolution engine.
    
    使用方式:
        composite = CompositeNetwork(network, kernel)
        composite.add_independent_path(path_1)
        composite.add_independent_path(path_2)
        composite.set_cross_coupling(0, 1, strength=0.5)
        result = composite.evolve_to_closure(max_steps=5000)
    Usage:
        composite = CompositeNetwork(network, kernel)
        composite.add_independent_path(path_1)
        composite.add_independent_path(path_2)
        composite.set_cross_coupling(0, 1, strength=0.5)
        result = composite.evolve_to_closure(max_steps=5000)
    
    参数:
        network: 共享的信息像素网络 | Shared information pixel network
        kernel: 耦合核 | Coupling kernel
    Args:
        network: Shared information pixel network
        kernel: Coupling kernel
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
        
        # 独立路径集合 | Collection of independent closed cycles
        self._paths: List[List[int]] = []
        # 嵌套路径集合 | Collection of nested cycle pairs
        self._nested_paths: List[NestedPath] = []
        # 交叉耦合 | Cross-path coupling manager
        self._cross_coupling = CrossCoupling()
        # 链式耦合(顺序依赖的路径链) | Chain couplings (sequential dependency between cycles)
        self._chain_couplings: List[Tuple[int, int, float]] = []
        
        # 各路径的独立演化引擎 | Isolated Hexad evolution engine for each cycle
        self._engines: Dict[int, HexadSystem] = {}
        
        # 收敛状态 | Global convergence flag
        self._converged = False
        # 各路径拓扑荷缓存 | Cached topological charge for each path ID
        self._path_charges: Dict[int, float] = {}
    
    # ========== 路径管理 | Path Management ==========
    
    def add_independent_path(self, path: List[int]) -> int:
        """
        添加独立闭合路径.
        Add an independent closed cycle path.
        
        参数:
            path: 闭合路径的像素索引列表(首尾必须相同) | List of pixel indices forming closed loop (first == last)
        
        返回:
            路径 ID | Unique path ID
        Args:
            path: List of pixel indices forming closed loop (first element equals last element)
        
        Returns:
            int: Unique path ID for the newly added cycle
        """
        if len(path) < 3:
            raise ValueError(f"Path must have at least 3 nodes, got {len(path)}")
        if path[0] != path[-1]:
            raise ValueError(
                f"Path must be closed (first=last). Got first={path[0]}, last={path[-1]}"
            )
        
        path_id = len(self._paths)
        self._paths.append(path)
        
        # 为该路径创建独立的六元组引擎 | Initialize dedicated Hexad engine for this cycle
        hexad = HexadSystem(
            M=StateManifold(dimension=len(path) - 1),
            A0=SymmetryAlgebra(base_group="Z2"),
            g=StructureMetric(metric_type="isoperimetric", uniformity_threshold=0.95),
            D=EvolutionOperator(learning_rate=0.1, max_iterations=5000),
            I=TopologicalConstraint(target_charge=None, integer_tolerance=1e-6),
            T=InternalTime(),
        )
        hexad.configure(self.network, self.kernel)
        self._engines[path_id] = hexad
        
        return path_id
    
    def add_nested_path(
        self,
        outer_path_id: int,
        inner_path_id: int,
        nesting_depth: int = 1,
    ) -> None:
        """
        添加嵌套路径关系.
        Register a nested cycle pair relationship.
        
        参数:
            outer_path_id: 外层路径 ID | Outer cycle path ID
            inner_path_id: 内层路径 ID | Inner cycle path ID
            nesting_depth: 嵌套深度 | Nesting hierarchy depth
        Args:
            outer_path_id: Path ID of outer surrounding cycle
            inner_path_id: Path ID of inner enclosed cycle
            nesting_depth: Hierarchy depth of nesting
        """
        if outer_path_id >= len(self._paths) or inner_path_id >= len(self._paths):
            raise ValueError(f"Path ID out of range. Total paths: {len(self._paths)}")
        
        nested = NestedPath(
            outer_cycle=self._paths[outer_path_id],
            inner_cycle=self._paths[inner_path_id],
            nesting_depth=nesting_depth,
        )
        self._nested_paths.append(nested)
    
    # ========== 耦合管理 | Coupling Management ==========
    
    def set_cross_coupling(self, path_a: int, path_b: int, strength: float) -> None:
        """
        设置两个独立路径之间的交叉耦合强度.
        Set cross coupling strength between two independent cycles.
        
        参数:
            path_a: 路径 A 的 ID | Path A ID
            path_b: 路径 B 的 ID | Path B ID
            strength: 耦合强度 κ_{ab} >= 0 | Coupling strength κ_{ab} >= 0
        Args:
            path_a: ID of first cycle
            path_b: ID of second cycle
            strength: Non-negative coupling coefficient κ_{ab}
        """
        if path_a >= len(self._paths) or path_b >= len(self._paths):
            raise ValueError(f"Path ID out of range. Total paths: {len(self._paths)}")
        if path_a == path_b:
            raise ValueError("Cannot set cross-coupling on the same path")
        
        self._cross_coupling.set_coupling(path_a, path_b, strength)
    
    def add_chain_coupling(self, path_a: int, path_b: int, strength: float) -> None:
        """
        添加链式耦合:路径 A 的闭合是路径 B 闭合的前提.
        Add sequential chain coupling: closure of path A is prerequisite for path B.
        
        参数:
            path_a: 前置路径 ID | Predecessor cycle ID
            path_b: 后置路径 ID | Dependent cycle ID
            strength: 耦合强度 | Coupling strength coefficient
        Args:
            path_a: ID of prerequisite cycle
            path_b: ID of dependent cycle
            strength: Coupling strength factor
        """
        if path_a >= len(self._paths) or path_b >= len(self._paths):
            raise ValueError(f"Path ID out of range. Total paths: {len(self._paths)}")
        
        self._chain_couplings.append((path_a, path_b, strength))
    
    # ========== 拓扑构建 | Topology Construction ==========
    
    def build_composite_topology(self) -> Dict:
        """
        构建复合拓扑结构:多路径 + 耦合关系映射.
        Construct full composite topology metadata: cycles + all coupling relations.
        
        返回:
            topology_info: 包含所有路径、耦合关系、嵌套结构的信息
        Returns:
            dict: Topology metadata containing cycles, cross couplings, chain couplings and nested pairs
        """
        return {
            'num_paths': len(self._paths),
            'paths': [p.copy() for p in self._paths],
            'cross_couplings': self._cross_coupling.get_all_couplings(),
            'chain_couplings': list(self._chain_couplings),
            'nested_paths': [
                {
                    'outer': n.outer_cycle,
                    'inner': n.inner_cycle,
                    'depth': n.nesting_depth,
                }
                for n in self._nested_paths
            ],
        }
    
    # ========== 协同演化 | Coordinated Evolution ==========
    
    def evolve_to_closure(self, max_steps: int = 5000) -> EvolutionResult:
        """
        多路径协同演化,同时满足所有闭合条件.
        Co-evolve all cycles to simultaneously satisfy all phase closure constraints.
        
        演化策略:
            1. 如果有链式耦合,先闭合前置路径,再闭合后置路径
            2. 如果有交叉耦合,各路径并行演化但共享相位更新
            3. 嵌套路径的外层拓扑荷由内层决定
        Evolution strategy:
            1. If chain couplings exist, close prerequisite cycles sequentially before dependent cycles
            2. If cross couplings exist, evolve all cycles in parallel with shared phase updates
            3. Topological charge of outer nested cycles is determined by inner cycle charge
        
        参数:
            max_steps: 最大演化步数 | Maximum allowed evolution iterations
        
        返回:
            EvolutionResult: 包含所有路径的独立拓扑荷和收敛状态
        Args:
            max_steps: Upper limit for total evolution iterations
        
        Returns:
            EvolutionResult: Aggregated result with individual cycle topological charges and global convergence flag
        """
        num_paths = len(self._paths)
        if num_paths == 0:
            raise RuntimeError("No paths added. Call add_independent_path() first.")
        
        phases = np.array([p.phi for p in self.network.pixels], dtype=np.int32)
        all_converged = False
        
        for step in range(max_steps):
            # 处理链式耦合:按顺序演化 | Process chain dependencies via ordered sequential evolution
            if self._chain_couplings:
                all_converged = self._evolve_chain_order(phases)
            else:
                all_converged = self._evolve_parallel(phases)
            
            if all_converged:
                break
        
        # 计算各路径拓扑荷 | Calculate topological charge for every independent cycle
        self._compute_all_path_charges()
        
        return self._build_result(step + 1)
    
    def _evolve_chain_order(self, phases: np.ndarray) -> bool:
        """链式耦合演化:按依赖顺序逐个闭合 | Sequential evolution for chain-coupled cycles, ordered by dependency graph"""
        all_converged = True
        
        # 构建依赖顺序 | Generate topological sort order from dependency graph
        ordered = self._topological_sort()
        
        for path_id in ordered:
            engine = self._engines[path_id]
            fr, energy = engine._engine.step()
            if fr > 1e-9:
                all_converged = False
            
            # 将演化结果同步回共享网络 | Sync updated phase state back to shared pixel network
            phases = engine._engine._phases.copy()
        
        return all_converged
    
    def _evolve_parallel(self, phases: np.ndarray) -> bool:
        """并行演化:所有路径同时更新,交叉耦合作为额外驱动力 | Parallel evolution for independent cycles with cross-coupling driving force"""
        all_converged = True
        
        for path_id, engine in self._engines.items():
            # 基础演化 | Base intrinsic evolution step
            fr, energy = engine._engine.step()
            
            # 添加交叉耦合的额外驱动力 | Inject additional driving force from cross couplings
            for other_id, other_engine in self._engines.items():
                if other_id == path_id:
                    continue
                coupling = self._cross_coupling.get_coupling(path_id, other_id)
                if coupling > 0:
                    # 交叉耦合调整:将其他路径的相位信息作为额外牵引 | Cross-coupling correction: pull shared pixels toward phase state of paired cycle
                    self._apply_cross_coupling(path_id, other_id, coupling)
            
            if fr > 1e-9:
                all_converged = False
        
        return all_converged
    
    def _apply_cross_coupling(self, path_a: int, path_b: int, strength: float) -> None:
        """应用交叉耦合:路径 B 的相位闭合状态影响路径 A | Apply cross coupling force: phase state of path B imposes correction on path A"""
        engine_a = self._engines[path_a]
        engine_b = self._engines[path_b]
        
        phases_a = engine_a._engine._phases
        phases_b = engine_b._engine._phases
        
        path_a_nodes = self._paths[path_a]
        path_b_nodes = self._paths[path_b]
        
        # 找到两路径的共享像素 | Locate shared pixel nodes between two cycles
        shared = set(path_a_nodes) & set(path_b_nodes)
        
        for node in shared:
            # 共享像素上的相位差产生交叉驱动力 | Phase difference on shared pixels generates cross-coupling correction term
            delta = wrap_phase_diff(phases_a[node], phases_b[node], self.q)
            # 调整:使两路径在共享像素上的相位趋于一致 | Correction term to align phases of both cycles on shared nodes
            correction = int(round(strength * self.kernel(delta) * 0.1))
            phases_a[node] = (phases_a[node] + correction) % self.q
    
    def _topological_sort(self) -> List[int]:
        """拓扑排序:确定链式耦合的演化顺序 | Kahn's algorithm topological sort to resolve chain coupling execution order"""
        in_degree = {i: 0 for i in range(len(self._paths))}
        graph = {i: [] for i in range(len(self._paths))}
        
        for (a, b, _) in self._chain_couplings:
            graph[a].append(b)
            in_degree[b] += 1
        
        # Kahn 算法 | Kahn's algorithm for topological sorting
        queue = [i for i, d in in_degree.items() if d == 0]
        result = []
        
        while queue:
            node = queue.pop(0)
            result.append(node)
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        # 如果有环,追加剩余节点 | Append residual nodes if cyclic dependency exists
        for i in range(len(self._paths)):
            if i not in result:
                result.append(i)
        
        return result
    
    # ========== 拓扑荷计算 | Topological Charge Calculation ==========
    
    def _compute_all_path_charges(self) -> None:
        """计算所有独立路径的拓扑荷 | Compute winding number (topological charge) for every independent cycle"""
        for path_id, engine in self._engines.items():
            path = self._paths[path_id]
            phases = list(engine._engine._phases)
            I = compute_path_winding_number(path, phases, self.q)
            self._path_charges[path_id] = I
    
    def compute_nested_winding(self) -> Dict[int, float]:
        """
        计算嵌套路径的复合拓扑荷.
        验证:外层 = 内层 × 嵌套深度.
        Calculate composite topological charge for nested cycle pairs.
        Verification rule: Outer charge = Inner charge × nesting depth.
        
        返回:
            nested_charges: {嵌套路径索引: 外层拓扑荷}
        Returns:
            dict: Map nested pair index to outer cycle topological charge
        """
        results = {}
        for idx, nested in enumerate(self._nested_paths):
            outer_I = self._path_charges.get(
                self._get_path_id_by_cycle(nested.outer_cycle), 0.0
            )
            inner_I = self._path_charges.get(
                self._get_path_id_by_cycle(nested.inner_cycle), 0.0
            )
            nested.set_charges(outer_I, inner_I)
            results[idx] = outer_I
        return results
    
    def _get_path_id_by_cycle(self, cycle: List[int]) -> int:
        """根据路径节点列表查找路径 ID | Look up path ID by matching full cycle node list"""
        for idx, path in enumerate(self._paths):
            if path == cycle:
                return idx
        return -1
    
    def compute_cross_coupling(self) -> Dict[Tuple[int, int], float]:
        """
        计算交叉耦合强度.
        Query all stored cross coupling strength coefficients.
        
        返回:
            couplings: {(path_a, path_b): strength}
        Returns:
            dict: Mapping of cycle ID pairs to their cross coupling strength
        """
        return self._cross_coupling.get_all_couplings()
    
    # ========== 结果构建 | Result Assembly ==========
    
    def _build_result(self, steps_taken: int) -> EvolutionResult:
        """构建标准 EvolutionResult | Assemble standardized EvolutionResult output object"""
        phases = np.array([p.phi for p in self.network.pixels])
        defects = detect_holes_dynamic(self.network, list(phases), self.q)
        
        # 验证嵌套关系 | Validate mathematical nesting charge relation
        nested_verified = all(
            n.verify_nesting_relation()
            for n in self._nested_paths
            if n.outer_charge is not None and n.inner_charge is not None
        )
        
        # 检查所有路径是否闭合 | Check all cycles satisfy integer topological charge closure
        all_closed = all(
            abs(I - round(I)) < 1e-6
            for I in self._path_charges.values()
        )
        
        return EvolutionResult(
            converged=all_closed,
            steps_taken=steps_taken,
            final_phases=phases,
            topological_defects=len(defects),
            topological_charges=dict(self._path_charges),
            stats={
                'num_paths': len(self._paths),
                'path_charges': dict(self._path_charges),
                'all_paths_closed': all_closed,
                'nested_relations_verified': nested_verified,
                'cross_coupling_count': self._cross_coupling.num_couplings,
                'chain_coupling_count': len(self._chain_couplings),
            }
        )
    
    def get_result(self) -> EvolutionResult:
        """获取当前演化结果 | Fetch current topological evolution state as EvolutionResult"""
        self._compute_all_path_charges()
        return self._build_result(0)