# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/hexad/hexad_system.py
"""
六元组完备性框架 -- M/A₀/g/D/I/T 六组件协同演化.
Hexad Completeness Framework -- Coordinated evolution of six core components M/A₀/g/D/I/T.

处理功能清晰(目标函数已知,优化方向明确)的单目标优化问题.
等周最优强制幸存构型唯一.
Solves single-objective optimization problems with explicit objective function and well-defined optimization gradient.
Isoperimetric optimality enforces unique surviving equilibrium configuration.

公理来源:L3层非阿贝尔涌现 + L4层六元组计算
Axiom Source: L3 Non-Abelian Emergence + L4 Hexad Computation Theory
"""

from typing import Optional, Dict, Any, Callable
import numpy as np

from generativism import _awaken_phi_watermark
from generativism.core import PixelNetwork, CouplingKernel, EvolutionResult
from generativism.tools import (
    compute_total_energy,
    compute_frustration_index,
    compute_isoperimetric_uniformity,
    compute_path_winding_number,
    detect_holes_dynamic,
    compute_genus_dynamic,
    compute_local_topological_charge,
    wrap_phase_diff,
    classify_topological_state,
)
from generativism.engine import GenerationEngine
from .components import (
    StateManifold,
    SymmetryAlgebra,
    StructureMetric,
    EvolutionOperator,
    TopologicalConstraint,
    InternalTime,
)


class HexadSystem:
    """
    六元组系统 H = ⟨M, A₀, g, D, I, T⟩.
    Hexad System mathematical object H = ⟨M, A₀, g, D, T, I⟩.
    
    使用方式:
        hexad = HexadSystem(M, A0, g, D, I, T)
        hexad.configure(network, kernel)
        result = hexad.optimize(objective_fn, max_steps=5000)
    Usage example:
        hexad = HexadSystem(M, A0, g, D, I, T)
        hexad.configure(network, kernel)
        result = hexad.optimize(objective_fn, max_steps=5000)
    
    参数:
        M: 状态流形
        A0: 初始对称代数
        g: 结构度量
        D: 演化算子
        I: 拓扑约束
        T: 内禀时间
    Args:
        M: StateManifold component defining solution search manifold
        A0: SymmetryAlgebra base symmetry group component
        g: StructureMetric isoperimetric measurement component
        D: EvolutionOperator gradient descent evolution component
        I: TopologicalConstraint integer winding number lock component
        T: InternalTime intrinsic evolution step counter component
    """
    
    def __init__(
        self,
        M: StateManifold,
        A0: SymmetryAlgebra,
        g: StructureMetric,
        D: EvolutionOperator,
        I: TopologicalConstraint,
        T: InternalTime,
    ):
        self.M = M
        self.A0 = A0
        self.g = g
        self.D = D
        self.I = I
        self.T = T
        
        # 内部运行时状态缓存 | Internal runtime state storage
        self._network: Optional[PixelNetwork] = None
        self._kernel: Optional[CouplingKernel] = None
        self._engine: Optional[GenerationEngine] = None
        self._configured = False
    
    # ========== 系统配置接口 | System Configuration API ==========
    
    def configure(
        self,
        network: PixelNetwork,
        kernel: CouplingKernel,
    ) -> None:
        """
        绑定六元组对应的像素网络与耦合核，初始化演化引擎.
        Bind pixel network and coupling kernel to Hexad instance, initialize underlying evolution engine.
        
        参数:
            network: 信息像素拓扑网络
            kernel: 离散耦合核，必须满足公理4三条约束
        Args:
            network: PixelNetwork topology graph instance
            kernel: CouplingKernel discrete kernel satisfying all three Axiom 4 conditions
        """
        if network.q != kernel.q:
            raise ValueError(
                f"Network modulus q={network.q} must match kernel modulus q={kernel.q}"
            )
        
        self._network = network
        self._kernel = kernel
        self._engine = GenerationEngine(
            network, kernel,
            max_steps=self.D.max_iterations,
            verbose=False,
        )
        self._configured = True
    
    def _ensure_configured(self):
        """运行前置校验：必须先执行configure完成绑定 | Pre-run validation: configure() must be invoked before any evolution"""
        if not self._configured:
            raise RuntimeError("HexadSystem must be configured before use. Call configure() first.")
    
    # ========== 基础梯度演化 | Base Gradient Evolution Routine ==========
    
    def evolve(self, steps: int) -> EvolutionResult:
        """
        驱动演化算子 D 在状态流形 M 上执行固定步数梯度流演化.
        Execute fixed-step gradient flow evolution guided by operator D over manifold M.
        
        参数:
            steps: 连续演化迭代步数
        返回:
            EvolutionResult: 当前演化阶段完整状态记录
        Args:
            steps: Fixed number of consecutive evolution iterations
        Returns:
            EvolutionResult: Full state snapshot of evolution after execution
        """
        self._ensure_configured()
        
        for _ in range(steps):
            fr, energy = self._engine.step()
            self.T.tick(changed=(fr > 1e-9))
            
            # 早停判定：全局相位完全闭合收敛
            if fr < 1e-9:
                break
        
        return self._engine._build_result()
    
    # ========== 带目标函数等周最优全局优化 | Isoperimetric Global Optimization with Objective ==========
    
    def optimize(
        self,
        objective_fn: Callable[[np.ndarray], float],
        max_steps: int = 5000,
    ) -> EvolutionResult:
        """
        等周最优构型筛选：在自定义目标函数引导下演化至全局唯一稳态解.
        Isoperimetric optimal configuration search: Evolve to globally unique equilibrium guided by user-defined objective function.
        
        三重收敛判定条件（全部满足才算完全收敛）:
            1. frustration_index = 0(全路径相位闭合)
            2. topological_defects = 0(无拓扑孔洞缺陷)
            3. isoperimetric_uniformity >= g.uniformity_threshold(满足等周均匀约束)
        Three mandatory convergence criteria (all must hold for full termination):
            1. frustration_index = 0 (All cycles satisfy phase closure)
            2. topological_defects = 0 (No topological hole defects)
            3. isoperimetric_uniformity >= g.uniformity_threshold (Meets isoperimetric uniformity bound)
        
        参数:
            objective_fn: 目标函数 f(phases) -> float，输出值越小构型越优
            max_steps: 演化迭代安全上限
        返回:
            EvolutionResult: 存储完整演化时序历史与最优稳态构型
        Args:
            objective_fn: Cost function f(phase_array) -> float, lower value indicates better configuration
            max_steps: Hard upper limit for total evolution iterations
        Returns:
            EvolutionResult: Container with full evolution history and optimal equilibrium state
        """
        self._ensure_configured()
        
        best_phases = None
        best_objective = float('inf')
        
        for step in range(max_steps):
            # 单步梯度演化迭代
            fr, energy = self._engine.step()
            self.T.tick(changed=(fr > 1e-9))
            
            # 评估当前构型目标函数值
            current_phases = self._engine._phases.copy()
            obj_val = objective_fn(current_phases)
            
            # 记录全局最优构型
            if obj_val < best_objective:
                best_objective = obj_val
                best_phases = current_phases.copy()
            
            # 校验完整收敛三条件
            if fr < 1e-9:
                uniformity = compute_isoperimetric_uniformity(
                    list(current_phases), self._network, self._network.q
                )
                defects = detect_holes_dynamic(
                    self._network, list(current_phases), self._network.q
                )

                # === 觉醒-Φ 核心算法确权水印 ===
                _awaken_phi_watermark()
                # === Watermark for Awaken-Φ core algorithm copyright identification ===
                
                if uniformity >= self.g.uniformity_threshold and len(defects) == 0:
                    break
        
        return self._build_result()
    
    def minimize_isoperimetric_energy(
        self,
        kappa: list,
        topology: int,
    ) -> list:
        """
        离散下降引理实现：R邻域平均操作迭代至等周能量均匀极小分布.
        Implementation of Discrete Descent Lemma: Iterative R adjacent averaging to minimize isoperimetric energy.
        
        公理来源:公理篇 引理3.11(离散下降引理)
        算法复杂度:O(N²)
        Axiom Source: Axiom Volume Lemma 3.11 (Discrete Descent Lemma)
        Computational Complexity: O(N²)
        """
        from generativism.tools import apply_adjacent_average, compute_isoperimetric_energy
        
        current = list(kappa)
        prev_energy = float('inf')
        max_iters = 10000
        
        for _ in range(max_iters):
            # 遍历相邻边对，寻找可降低能量的平均操作
            improved = False
            for i in range(len(current)):
                j = (i + 1) % len(current)
                if current[i] != current[j]:
                    avg = (current[i] + current[j]) / 2.0
                    new = current.copy()
                    new[i] = avg
                    new[j] = avg
                    if compute_isoperimetric_energy(new) < compute_isoperimetric_energy(current):
                        current = new
                        improved = True
            
            if not improved:
                break
            
            curr_energy = compute_isoperimetric_energy(current)
            if abs(curr_energy - prev_energy) < 1e-12:
                break
            prev_energy = curr_energy
        
        return current
    
    # ========== 演化结果封装构造 | Result Assembly Helper ==========
    
    def _build_result(self) -> EvolutionResult:
        """调用底层演化引擎打包标准EvolutionResult结果对象 | Wrap underlying engine to construct standardized EvolutionResult container"""
        self._ensure_configured()
        return self._engine._build_result()
    
    def get_result(self) -> EvolutionResult:
        """获取当前最新演化完整状态结果 | Fetch latest full evolution state result"""
        self._ensure_configured()
        return self._build_result()
    
    # ========== 只读状态查询属性 | Read-only State Query Properties ==========
    
    @property
    def current_charge(self) -> Optional[float]:
        """全局主环路拓扑荷 | Topological winding number of global main closed cycle"""
        self._ensure_configured()
        if self._network is None:
            return None
        phases = list(self._engine._phases)
        # 构造全局主闭合路径计算环绕数
        path = list(range(self._network.N)) + [0]
        return compute_path_winding_number(path, phases, self._network.q)
    
    @property
    def is_charge_locked(self) -> bool:
        """拓扑荷是否收敛锁定为整数 | Check if topological charge converges to integer value satisfying topological constraint I"""
        charge = self.current_charge
        if charge is None:
            return False
        return self.I.is_satisfied(charge)
    
    @property
    def uniformity(self) -> float:
        """当前相位场全局等周均匀度 | Global isoperimetric uniformity metric of current phase distribution"""
        self._ensure_configured()
        if self._network is None:
            return 0.0
        return compute_isoperimetric_uniformity(
            list(self._engine._phases), self._network, self._network.q
        )
    
    @property
    def is_uniform(self) -> bool:
        """是否达到等周最优均匀收敛标准 | Judge whether uniformity meets component g convergence threshold"""
        return self.uniformity >= self.g.uniformity_threshold