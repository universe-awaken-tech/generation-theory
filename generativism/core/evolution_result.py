# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/evolution_result.py
"""统一演化结果容器，全模块通用数据结构
Unified evolution result container, shared data structure across all modules
"""

from typing import List, Optional, Dict
import numpy as np
from dataclasses import dataclass, field


@dataclass
class EvolutionResult:
    """
    统一结果容器(所有模块共用)
    Unified result container (shared by all library modules)
    
    记录一次完整演化的全部状态信息.
    Store full state information of one complete evolution run.
    
    公理来源:公理3(生成演化)
    Axiom Source: Axiom 3 (Generative Evolution)
    """
    # 收敛状态 | Global convergence state flag
    converged: bool
    steps_taken: int

    # 最终相位配置 | Final stabilized phase array of all pixels
    final_phases: np.ndarray

    # 能量历史 | Full energy value log over evolution steps
    energy_history: List[float] = field(default_factory=list)

    # 受挫指数历史 | Frustration index time series record
    frustration_history: List[float] = field(default_factory=list)

    # 拓扑荷字典，路径ID映射拓扑荷 | Topological charge map: path ID -> winding number
    topological_charges: Optional[Dict[int, float]] = None

    # 拓扑缺陷计数 | Total count of dynamic topological defects
    topological_defects: int = 0

    # 自定义扩展统计信息 | Extended custom statistical metrics
    stats: Dict = field(default_factory=dict)

    @property
    def is_steady_state(self) -> bool:
        """是否达到稳态(受挫指数为零) | Judge whether system reaches steady state (frustration index near zero)"""
        if self.frustration_history:
            return abs(self.frustration_history[-1]) < 1e-9
        return False

    @property
    def final_energy(self) -> float:
        """最终能量 | Final system energy after evolution terminates"""
        return self.energy_history[-1] if self.energy_history else float('inf')