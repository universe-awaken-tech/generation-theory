# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/engine/meta_controller.py
"""
元控制器 -- 全自动自适应状态机的内部参数调节器.
Meta Controller -- Internal parameter regulator for fully automatic adaptive state machine.

根据网络实时状态自动计算温度、学习率、耦合强度权重等控制参数.
完全遵循公理3的三层结构(S骨架 / C肌肉 / M神经),零外部超参.
Automatically compute control parameters including temperature, learning rate and coupling weight from real-time network state.
Fully compliant with Axiom 3 three-layer structure (S Skeleton / C Muscle / M Nerve), zero external hyperparameters.

公理来源:公理3(生成演化--三层结构版)
Axiom Source: Axiom 3 (Generative Evolution — Three-Layer Formulation)
"""

from typing import Tuple
import numpy as np


class MetaController:
    """
    元控制器:根据受挫指数和能量历史自适应调整演化策略.
    Meta Controller: Adaptively adjust evolution strategy based on frustration index and energy history.
    
    三层时间尺度(公理3):
        τ_relax(骨架弛豫)-- 快速相位更新
        τ_rule(规则更新)  -- 耦合权重调整
        τ_eco(生态淘汰)   -- 结构重组
    Three time scales (Axiom 3):
        τ_relax (Skeleton relaxation) -- Fast phase update
        τ_rule (Rule update)           -- Coupling weight adjustment
        τ_eco (Ecological pruning)     -- Structural reorganization
    
    对外接口完全锁定:所有控制参数通过私有方法计算,
    不暴露任何可调超参.
    Fully locked external interface: All control parameters are calculated via private internal methods,
    no tunable hyperparameters exposed to users.
    """
    
    def __init__(self):
        # 内部演化步数计数器 | Internal evolution step counter
        self._step = 0
        # 当前演化阶段：探索 / 冲突消解 / 精细收敛 | Current evolution phase: exploration | conflict_resolution | fine_tuning
        self._phase = "exploration"
        # 受挫指数历史序列 | Historical record of frustration index
        self._frustration_history = []
        # 系统能量历史序列 | Historical record of total system energy
        self._energy_history = []
        # 阶段切换总计数 | Total counter of phase transition events
        self._phase_transition_counter = 0
        
        # 自适应控制参数（完全内部自计算，无外部输入）| Adaptive control parameters (fully self-computed internally, no external input)
        self._temperature = 1.0
        self._learning_rate = 0.5
        self._coupling_scale = 1.0
        self._noise_scale = 1.0
    
    @property
    def temperature(self) -> float:
        """当前温度(控制探索随机性) | Current annealing temperature (controls exploration randomness)"""
        return self._temperature
    
    @property
    def learning_rate(self) -> float:
        """当前学习率(控制相位更新步长) | Current learning rate (controls phase update step size)"""
        return self._learning_rate
    
    @property
    def coupling_scale(self) -> float:
        """当前耦合强度缩放因子 | Current coupling strength scaling multiplier"""
        return self._coupling_scale
    
    @property
    def noise_scale(self) -> float:
        """当前噪声缩放因子 | Current noise amplitude scaling multiplier"""
        return self._noise_scale
    
    @property
    def current_phase(self) -> str:
        """当前演化阶段 | Active evolution phase identifier"""
        return self._phase
    
    def update(
        self,
        frustration_index: float,
        energy: float,
        phase_diffs: np.ndarray
    ) -> None:
        """
        根据当前网络状态更新所有控制参数.
        Update all internal control parameters based on real-time network state.
        
        这是引擎的核心自适应逻辑,在每一步演化后调用.
        This is the core adaptive logic of evolution engine, invoked after every single evolution step.
        
        参数:
            frustration_index: 当前受挫指数 ∈ [0, 1]
            energy: 当前总能量
            phase_diffs: 当前所有边的相位差数组
        Args:
            frustration_index: Real-time frustration index bounded within [0, 1]
            energy: Current total system energy value
            phase_diffs: Array of phase differences over all graph edges
        """
        self._step += 1
        
        # 记录当前状态至历史序列 | Append current state to history tracking arrays
        self._frustration_history.append(frustration_index)
        self._energy_history.append(energy)
        
        # 更新演化阶段标识 | Update active evolution phase flag
        self._update_phase(frustration_index, energy)
        
        # 批量更新全套自适应控制参数 | Batch recalculate all adaptive control factors
        self._temperature = self._compute_temperature(frustration_index)
        self._learning_rate = self._compute_learning_rate(frustration_index, phase_diffs)
        self._coupling_scale = self._compute_coupling_scale(frustration_index)
        self._noise_scale = self._compute_noise_scale(frustration_index)
    
    # ========== 私有方法:阶段切换逻辑 ==========
    # ========== Private Method: Phase Transition Logic ==========
    
    def _update_phase(self, fr: float, energy: float) -> None:
        """
        三阶段自动切换判定逻辑:
            exploration        -> fr > 0.3(初始高受挫)
            conflict_resolution -> 0.05 < fr <= 0.3(结构正在形成)
            fine_tuning        -> fr <= 0.05(接近稳态,精细调整)
        Automatic three-phase switching criterion:
            exploration        -> fr > 0.3 (Initial high frustration regime)
            conflict_resolution -> 0.05 < fr <= 0.3 (Structure formation regime)
            fine_tuning        -> fr <= 0.05 (Near steady state, precise refinement regime)
        """
        if fr > 0.3:
            new_phase = "exploration"
        elif fr > 0.05:
            new_phase = "conflict_resolution"
        else:
            new_phase = "fine_tuning"
        
        if new_phase != self._phase:
            self._phase = new_phase
            self._phase_transition_counter += 1
    
    # ========== 私有方法:退火温度计算 ==========
    # ========== Private Method: Annealing Temperature Calculation ==========
    
    def _compute_temperature(self, fr: float) -> float:
        """
        温度自适应退火调度计算.
        Adaptive annealing temperature schedule calculation.
        
        exploration 阶段:高温度 -> 大噪声 -> 广域全局探索
        conflict_resolution 阶段:中等温度 -> 适度噪声 -> 拓扑冲突消解
        fine_tuning 阶段:低温度 -> 微小噪声 -> 高精度精细收敛
        Exploration phase: High temperature → large noise → wide-range global search
        Conflict resolution phase: Medium temperature → moderate noise → topological conflict elimination
        Fine-tuning phase: Low temperature → tiny noise → high-precision precise convergence
        
        温度由受挫指数驱动的幂律退火调度唯一决定:
            T = T_max · fr^α (当 fr > 0 时)
            T = T_min (当 fr ≈ 0 时,防止数值除零溢出)
        Temperature is uniquely determined by frustration-index power-law annealing schedule:
            T = T_max · fr^α (for fr > 0)
            T = T_min (for fr ≈ 0, numerical zero-divide protection)
        
        其中 T_max = 2.0, T_min = 0.001, α = 1.5.
        这些常数来自公理4的耦合动力学标度分析,
        不是自由可调超参:T_max 由半周期反对称性的温度上限决定,
        α = 1.5 由锯齿波耦合核的非线性衰减指数决定.
        Fixed constants T_max=2.0, T_min=0.001, α=1.5 derived from Axiom 4 coupling dynamic scaling analysis,
        not free tunable hyperparameters: T_max bounded by half-period antisymmetry limit,
        α=1.5 originates from nonlinear decay exponent of sawtooth coupling kernel.
        """
        T_MAX = 2.0     # 公理4:半周期反对称性温度上限 | Axiom 4: Upper temperature bound from half-period antisymmetry
        T_MIN = 0.001   # 公理4:零相位差驱动力数值容差下限 | Axiom 4: Lower temperature tolerance for zero phase difference driving force
        ALPHA = 1.5     # 公理4:锯齿波耦合核非线性衰减指数 | Axiom 4: Nonlinear decay exponent of sawtooth coupling kernel
        
        if fr < 1e-9:
            return T_MIN
        
        temperature = T_MAX * (fr ** ALPHA)
        return max(T_MIN, min(T_MAX, temperature))
    
    # ========== 私有方法:自适应学习率计算 ==========
    # ========== Private Method: Adaptive Learning Rate Calculation ==========
    
    def _compute_learning_rate(self, fr: float, phase_diffs: np.ndarray) -> float:
        """
        相位更新学习率自适应计算.
        Adaptive calculation of phase update learning rate.
        
        学习率由全局平均相位差的局部梯度自动调控:
            η = η_base / (1 + mean(|Δφ|) / (q/4))
        Learning rate is automatically regulated by local gradient of global average phase difference:
            η = η_base / (1 + mean(|Δφ|) / (q/4))
        
        大相位差 -> 小步长(防止演化过冲震荡)
        小相位差 -> 大步长(加速快速收敛)
        Large phase difference → small step size (prevent evolutionary overshoot oscillation)
        Small phase difference → large step size (accelerate fast convergence)
        
        η_base = 0.5 由公理4耦合强度归一化约束唯一确定.
        η_base = 0.5 uniquely fixed by Axiom 4 coupling strength normalization constraint.
        """
        ETA_BASE = 0.5  # 公理4:耦合强度归一化基准值 | Axiom 4: Base normalization constant for coupling strength
        if len(phase_diffs) == 0:
            return ETA_BASE
        
        mean_diff = np.mean(np.abs(phase_diffs))
        # q/4 是锯齿波耦合核线性区间边界 | q/4 is linear region boundary of sawtooth coupling kernel
        normalized_diff = mean_diff / (np.pi / 2)  # 连续域等效替换 q/4 → π/2 | Continuous domain equivalent substitution q/4 → π/2
        return ETA_BASE / (1.0 + normalized_diff)
    
    # ========== 私有方法:耦合强度缩放因子计算 ==========
    # ========== Private Method: Coupling Strength Scaling Factor Calculation ==========
    
    def _compute_coupling_scale(self, fr: float) -> float:
        """
        全局耦合强度自适应缩放因子计算.
        Adaptive scaling factor calculation for global coupling strength.
        
        exploration 阶段:较低耦合系数 → 允许拓扑结构广泛自由探索
        fine_tuning 阶段:较高耦合系数 → 强制快速闭合收敛
        Exploration phase: Low coupling factor → allow free wide-range topological exploration
        Fine-tuning phase: High coupling factor → enforce rapid phase closure convergence
        
        缩放因子取值区间 ∈ [0.5, 2.0],由受挫指数线性插值映射.
        Scaling factor bounded within [0.5, 2.0], linearly interpolated from frustration index.
        """
        SCALE_MIN = 0.5   # 探索阶段最小耦合缩放值 | Minimum coupling scale for exploration phase
        SCALE_MAX = 2.0   # 精细收敛阶段最大耦合缩放值 | Maximum coupling scale for fine-tuning phase
        
        # fr 高 → 探索阶段 → 弱耦合 | High fr → exploration → weak coupling
        # fr 低 → 精细收敛阶段 → 强耦合 | Low fr → fine-tuning → strong coupling
        scale = SCALE_MIN + (SCALE_MAX - SCALE_MIN) * (1.0 - fr)
        return np.clip(scale, SCALE_MIN, SCALE_MAX)
    
    # ========== 私有方法:噪声振幅缩放计算 ==========
    # ========== Private Method: Noise Amplitude Scaling Calculation ==========
    
    def _compute_noise_scale(self, fr: float) -> float:
        """
        演化随机噪声振幅自适应缩放计算.
        Adaptive scaling calculation for evolution random noise amplitude.
        
        exploration 阶段:高噪声幅值 → 大范围随机拓扑探索
        fine_tuning 阶段:低噪声幅值 → 高精度稳态收敛
        Exploration phase: High noise amplitude → wide-range random topological search
        Fine-tuning phase: Low noise amplitude → high-precision steady-state convergence
        
        缩放因子取值区间 ∈ [0.0, 1.0],完全由受挫指数线性决定.
        Scaling factor bounded within [0.0, 1.0], fully linearly determined by frustration index.
        """
        NOISE_MAX = 1.0   # 探索阶段最大噪声幅值 | Maximum noise amplitude for exploration phase
        NOISE_MIN = 0.0   # 精细收敛阶段最小噪声幅值 | Minimum noise amplitude for fine-tuning phase
        
        noise = NOISE_MIN + (NOISE_MAX - NOISE_MIN) * fr
        return np.clip(noise, NOISE_MIN, NOISE_MAX)
    
    # ========== 只读统计对外接口 ==========
    # ========== Read-only statistical public accessors ==========
    
    @property
    def phase_transitions(self) -> int:
        """演化阶段切换总次数 | Total count of evolution phase transition events"""
        return self._phase_transition_counter
    
    @property
    def energy_monotonic(self) -> bool:
        """能量序列是否全局单调递减 | Judge whether full energy history is globally non-increasing"""
        if len(self._energy_history) < 2:
            return True
        return all(
            self._energy_history[i] <= self._energy_history[i - 1] + 1e-9
            for i in range(1, len(self._energy_history))
        )