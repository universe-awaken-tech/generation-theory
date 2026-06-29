# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.
import numpy as np
from generativism import _awaken_phi_watermark

# 生成引擎 -- 公理3三层结构的全自动自适应状态机.
# Generation Engine -- Fully automatic adaptive state machine implementing Axiom 3 three-layer architecture.
#
# S(骨架):对象演化 -- 相位同步更新
# S (Skeleton): Object evolution -- Synchronized phase update for all vertices
# C(肌肉):耦合驱动 -- 耦合强度自适应调整
# C (Muscle): Coupling driving -- Adaptive tuning of coupling strength
# M(神经):规则演化 -- 网络拓扑重组(退耦-重组循环)
# M (Nerve): Rule evolution -- Network topology reorganization (decoupling & restructure cycle)
#
# 设计约束(公理直出):
# Design constraints (directly derived from core axioms):
#     1. 零外部超参: __init__ 只接收 network 和 kernel
#        Zero external hyperparameters: Constructor only accepts network and kernel as mandatory inputs
#     2. 三阶段自动切换: exploration -> conflict_resolution -> fine_tuning
#        Automatic three-phase switching: exploration -> conflict_resolution -> fine_tuning
#     3. 收敛自动停机: frustration_index = 0 时自动停止
#        Auto termination on convergence: Stop execution once frustration_index reaches zero
#     4. 私有接口锁定: 所有自适应逻辑以 _ 前缀封装
#        Locked private internal interface: All adaptive logic encapsulated in underscore-prefixed methods
#
# 公理来源: 公理3(生成演化) + 公理4(像素耦合)
# Axiom Source: Axiom 3 (Generative Evolution) + Axiom 4 (Pixel Phase Coupling)

from typing import Optional, List, Tuple
import numpy as np

from generativism.core import PixelNetwork, CouplingKernel, EvolutionResult, Pixel
from generativism.tools import (
    wrap_phase_diff,
    compute_total_energy,
    compute_frustration_index,
    compute_isoperimetric_uniformity,
    compute_local_topological_charge,
    detect_holes_dynamic,
)
from .meta_controller import MetaController


class GenerationEngine:
    """
    全自动自适应演化引擎.
    Fully automatic self-adaptive evolution engine.
    
    使用方式:
        engine = GenerationEngine(network, kernel)
        result = engine.run()  # 自动演化至收敛,无外部参数
    Usage:
        engine = GenerationEngine(network, kernel)
        result = engine.run()  # Auto-evolve until convergence with no manual external parameters
        
    参数:
        network: 初始像素网络
        kernel: 耦合核(必须满足公理4三条件)
        max_steps: 安全上限(仅兜底,正常由收敛条件自动停机),默认 10000
        verbose: 是否输出演化日志,默认 False
    Args:
        network: Initial pixel network topology instance
        kernel: Coupling kernel (must satisfy three mandatory Axiom 4 conditions)
        max_steps: Hard iteration safety ceiling (fallback only, normal run terminates by convergence), default 10000
        verbose: Toggle real-time evolution log printout, default False
    """
    
    def __init__(
        self,
        network: PixelNetwork,
        kernel: CouplingKernel,
        max_steps: int = 10000,
        verbose: bool = False
    ):
        # === 公理3自洽性验证 | Axiom 3 self-consistency validation ===
        if network.N == 0:
            raise ValueError("Cannot evolve an empty network (Axiom 2: finite state)")
        if network.q != kernel.q:
            raise ValueError(
                f"Network modulus q={network.q} must match kernel modulus q={kernel.q}"
            )
        
        self.network = network
        self.kernel = kernel
        self.q = network.q
        self.N = network.N
        self.max_steps = max_steps
        self.verbose = verbose
        
        # 元控制器:全自动参数调节 | Meta controller: Fully automatic adaptive parameter regulator
        self._meta = MetaController()
        
        # 演化状态跟踪缓存 | Evolution state tracking buffers
        self._step = 0
        self._phases = np.array([p.phi for p in network.pixels], dtype=np.int32)
        self._active_mask = np.array([p.is_active for p in network.pixels], dtype=bool)
        self._energy_history = []
        self._frustration_history = []
        self._uniformity_history = []
    
    # ========== 公共对外接口 | Public External API ==========
    
    def run(self) -> EvolutionResult:
        """
        执行全自动演化至收敛.
        Execute full automatic evolution loop until convergence condition triggers.
        
        停机条件(按优先级):
            1. frustration_index = 0 -> 收敛停机
            2. energy 连续 100 步不下降 -> 可能陷入伪稳态,激活 M 层
            3. step >= max_steps -> 安全上限兜底
        Termination conditions (priority ordered):
            1. frustration_index = 0 → Convergence complete, terminate loop
            2. Energy stagnant for 100 consecutive steps → Suspect pseudo-steady state, activate M-layer reorganization
            3. Iteration count reaches max_steps → Hard safety ceiling fallback
        
        返回:
            EvolutionResult: 包含完整的演化历史
        Returns:
            EvolutionResult: Aggregated result container storing full evolution time-series history
        """
        stagnation_counter = 0
        prev_energy = float('inf')
        
        while self._step < self.max_steps:
            # === S 层:骨架演化(相位同步更新)===
            # === S Layer: Skeleton evolution (synchronized global phase update) ===
            self._evolve_skeleton()
            
            # === 全局状态指标计算 ===
            # === Global state metric evaluation ===
            frustration = self._compute_frustration()
            energy = self._compute_energy()
            uniformity = self._compute_uniformity()
            
            self._frustration_history.append(frustration)
            self._energy_history.append(energy)
            self._uniformity_history.append(uniformity)
            
            if self.verbose and self._step % 100 == 0:
                print(
                    f"[Step {self._step}] "
                    f"phase={self._meta.current_phase}, "
                    f"fr={frustration:.4f}, "
                    f"energy={energy:.4f}, "
                    f"unif={uniformity:.4f}, "
                    f"T={self._meta.temperature:.3f}, "
                    f"η={self._meta.learning_rate:.3f}"
                )
            
            # === 停机条件1:完全收敛 ===
            # === Termination Condition 1: Full phase closure convergence ===
            if frustration < 1e-9:
                if self.verbose:
                    print(f"[Step {self._step}] Converged! frustration=0")
                break
            
            # === 停机条件2:能量平台期 -> 激活M层拓扑重组 ===
            # === Termination Condition 2: Energy stagnation → Trigger M-layer topology reorganization ===
            if abs(energy - prev_energy) < 1e-9:
                stagnation_counter += 1
                if stagnation_counter > 100:
                    if self.verbose:
                        print(f"[Step {self._step}] Energy stagnation detected, activating M-layer")
                    self._evolve_meta_layer()
                    stagnation_counter = 0
            else:
                stagnation_counter = 0
            prev_energy = energy
            
            # === C 层:肌肉驱动耦合权重更新 ===
            # === C Layer: Muscle evolution for coupling weight adjustment ===
            self._evolve_muscle()
            
            # === 元控制器自适应参数刷新 ===
            # === Refresh all adaptive control parameters via meta controller ===
            phase_diffs = self._compute_all_phase_diffs()
            self._meta.update(frustration, energy, phase_diffs)
            
            self._step += 1
        
        if self.verbose and self._step >= self.max_steps:
            print(f"[Step {self._step}] Max steps reached (safety limit)")
        
        return self._build_result()
    
    def step(self) -> Tuple[float, float]:
        """
        手动执行单步演化(用于外部精细控制).
        Manually execute single evolution iteration (for external fine-grained control).
        
        返回:
            (frustration_index, energy): 当前状态核心指标
        Returns:
            Tuple[float, float]: Current core state metrics (frustration index, total system energy)
        """
        self._evolve_skeleton()
        self._evolve_muscle()
        
        frustration = self._compute_frustration()
        energy = self._compute_energy()
        phase_diffs = self._compute_all_phase_diffs()
        
        self._meta.update(frustration, energy, phase_diffs)
        self._frustration_history.append(frustration)
        self._energy_history.append(energy)
        self._step += 1
        
        return (frustration, energy)
    
    # ========== S 层:骨架演化(全局相位同步更新)==========
    # ========== S Layer: Skeleton Evolution (Global Synchronized Phase Update) ==========
    
    def _evolve_skeleton(self) -> None:
        """
        公理3 S层:对象演化.
        Axiom 3 S-Layer: Object skeleton evolution.
        
        所有像素的相位同步更新(全局同步,保证公理4耦合读取的同时性).
        Synchronized phase update for all pixels (global synchronous update guarantees simultaneous coupling evaluation per Axiom 4).
        
        演化方程(公理4):
            φ_i^{(t+1)} = φ_i^{(t)} + ω_i + Σ κ_{ij} K(Δφ_{ij})
        Evolution equation (Axiom 4):
            φ_i^{(t+1)} = φ_i^{(t)} + ω_i + Σ κ_{ij} K(Δφ_{ij})
        
        在此简化实现中,固有频率 ω_i = 0(全局频率平衡条件),
        历史记忆项在稳态附近可忽略.
        In this simplified implementation intrinsic frequency ω_i = 0 (global frequency balance condition),
        historical memory terms are negligible near steady state.
        """
        new_phases = self._phases.copy()
        
        for i in range(self.N):
            if not self._active_mask[i]:
                continue
            
            # 计算单像素局部耦合驱动力 | Calculate local coupling driving force for single pixel
            force = 0.0
            for j in self.network.get_neighbors(i):
                if not self._active_mask[j]:
                    continue
                delta = wrap_phase_diff(self._phases[i], self._phases[j], self.q)
                kappa = self.network.get_coupling(i, j) * self._meta.coupling_scale
                force += kappa * self.kernel(delta)
            
            # 添加自适应高斯探索噪声(仅探索阶段生效) | Inject adaptive Gaussian exploration noise (active only in exploration phase)
            noise = 0.0
            if self._meta.noise_scale > 1e-9:
                noise = np.random.normal(0, self._meta.noise_scale * self.q / 8)
            
            # 相位增量更新(学习率控制步长幅度) | Phase increment update controlled by adaptive learning rate
            update = self._meta.learning_rate * force + noise
            new_phase = int(round(self._phases[i] + update))
            new_phases[i] = new_phase % self.q
        
        self._phases = new_phases
    
    # ========== C 层:肌肉驱动(耦合权重自适应调节)==========
    # ========== C Layer: Muscle Evolution (Adaptive Coupling Weight Regulation) ==========
    
    def _evolve_muscle(self) -> None:
        """
        公理3 C层:耦合驱动.
        Axiom 3 C-Layer: Coupling muscle driving evolution.
        
        耦合强度的自适应调整:
            - exploration 阶段:允许弱耦合边存在
            - fine_tuning 阶段:强化闭合路径上的耦合
        Adaptive regulation rule for coupling strength:
            - Exploration phase: Permit weak coupling edges to retain exploration freedom
            - Fine-tuning phase: Strengthen coupling along closed cycles to accelerate closure
        
        注意:此方法不直接修改 network.kappa,
        而是通过 _meta.coupling_scale 在 S 层中生效.
        本层负责记录和评估耦合状态.
        Note: This method does not directly mutate network.kappa storage;
        coupling strength is scaled indirectly via _meta.coupling_scale factor applied inside S-layer update.
        This layer only tracks and evaluates global coupling state statistics.
        """
        # C 层在当前实现中通过元控制器的 coupling_scale 间接生效
        # Future expansion: Direct modification of network edge coupling weights
        pass
    
    # ========== M 层:神经层(拓扑重组/退耦演化)==========
    # ========== M Layer: Nerve Rule Evolution (Topology Reorganization & Decoupling) ==========
    
    def _evolve_meta_layer(self) -> None:
        """
        公理3 M层:规则演化(退耦-重组循环).
        Axiom 3 M-Layer: Rule evolution (decoupling & topology restructure cycle).
        
        当能量进入平台期时触发:
            1. 识别持续高受挫的像素 -> 降低活跃度
            2. α = 0 的像素进入退耦态,释放耦合资源
            3. 活跃邻居重新分配耦合资源
        Triggered automatically when energy stagnation detected:
            1. Identify pixels with persistent high local frustration → reduce activity level α
            2. Pixels with α = 0 enter fully decoupled state and release coupling resources
            3. Remaining active vertices redistribute available coupling strength
        
        公理来源:公理3(M层操作语义)+ Sec.4.4.1(耗散规则)
        Axiom Source: Axiom 3 (M-layer operational semantics) + Dynamic Topology Sec.4.4.1 (Dissipation Rule)
        """
        # 遍历识别高局部受挫像素 | Scan all pixels to detect vertices with persistent high local frustration
        for i in range(self.N):
            if not self._active_mask[i]:
                continue
            
            # 计算该像素局部平均受挫 | Calculate average local frustration around target pixel
            local_fr = 0.0
            n_neighbors = 0
            for j in self.network.get_neighbors(i):
                if not self._active_mask[j]:
                    continue
                delta = wrap_phase_diff(self._phases[i], self._phases[j], self.q)
                if abs(delta) > self.q // 4:
                    local_fr += 1.0
                n_neighbors += 1
            
            if n_neighbors > 0 and local_fr / n_neighbors > 0.5:
                # 高受挫像素：递减活跃度 | High frustration vertex: decrement activity level α
                old_pixel = self.network.pixels[i]
                new_alpha = max(0, old_pixel.alpha - 1)
                if new_alpha == 0:
                    self._active_mask[i] = False
                # 原地更新像素六维状态 | Overwrite pixel six-dimensional state vector
                self.network.pixels[i] = Pixel(
                    phi=old_pixel.phi,
                    tau=old_pixel.tau,
                    alpha=new_alpha,
                    b=old_pixel.b,
                    g=old_pixel.g,
                    rho=old_pixel.rho
                )
    
    # ========== 全局状态指标计算工具 ==========
    # ========== Global State Metric Calculation Utilities ==========
    
    def _compute_frustration(self) -> float:
        """计算当前全局受挫指数 | Calculate global network frustration index from current phase field"""
        return compute_frustration_index(
            list(self._phases), self.network, self.q
        )
    
    def _compute_energy(self) -> float:
        """计算当前系统总耦合能量 | Calculate total system coupling energy of current topology"""
        edges = [(i, j, self.network.get_coupling(i, j))
                 for (i, j) in self.network.kappa if i < j]
        return compute_total_energy(list(self._phases), edges)
    
    def _compute_uniformity(self) -> float:
        """计算当前相位场等周均匀度 | Calculate isoperimetric uniformity metric of current phase distribution"""
        return compute_isoperimetric_uniformity(
            list(self._phases), self.network, self.q
        )
    
    def _compute_all_phase_diffs(self) -> np.ndarray:
        """计算全部有效边的相位差数组 | Evaluate phase difference array for all active graph edges"""
        diffs = []
        for (i, j) in self.network.kappa:
            if i < j and self._active_mask[i] and self._active_mask[j]:
                diffs.append(abs(wrap_phase_diff(self._phases[i], self._phases[j], self.q)))
        return np.array(diffs) if diffs else np.array([])
    
    # ========== 演化结果打包构造 ==========
    # ========== Final Evolution Result Assembly ==========
    
    def _build_result(self) -> EvolutionResult:
        """整合全部演化数据，构造标准EvolutionResult输出对象 | Aggregate all evolution history data to build standardized EvolutionResult container"""
        from generativism.core import EvolutionResult
        
        # 动态检测拓扑孔洞缺陷 | Dynamically detect topological hole defects in final phase field
        defects = detect_holes_dynamic(
            self.network, list(self._phases), self.q
        )
        
        # 逐像素计算局部拓扑荷 | Compute local topological charge for every pixel vertex
        charges = {}
        for i in range(self.N):
            neighbors = list(self.network.get_neighbors(i))
            local_I = compute_local_topological_charge(
                i, list(self._phases), neighbors, self.q
            )
            if abs(local_I) > 1e-9:
                charges[i] = local_I
        
        return EvolutionResult(
            converged=(self._frustration_history[-1] < 1e-9 if self._frustration_history else False),
            steps_taken=self._step,
            final_phases=self._phases.copy(),
            energy_history=self._energy_history.copy(),
            frustration_history=self._frustration_history.copy(),
            topological_charges=charges if charges else None,
            topological_defects=len(defects),
            stats={
                'phase_transitions': self._meta.phase_transitions,
                'energy_monotonic': self._meta.energy_monotonic,
                'uniformity_final': self._uniformity_history[-1] if self._uniformity_history else 0.0,
                'active_pixels': int(np.sum(self._active_mask)),
                'total_pixels': self.N,
            }
        )