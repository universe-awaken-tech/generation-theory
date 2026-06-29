# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/core/phase_field.py
"""相位场 φ: V -> [0, 2π)
Phase field φ: Mapping vertex set V to phase interval [0, 2π)
"""

from typing import List
import numpy as np


class PhaseField:
    """
    相位场 φ: V -> [0, 2π)
    Phase field mathematical object φ mapping each vertex to a phase value within [0, 2π).
    
    公理来源:公理4(像素耦合)+ 公理5(关联涌现原理)
    Axiom Source: Axiom 4 (Pixel Phase Coupling) + Axiom 5 (Correlation Emergence Principle)
    """
    
    def __init__(self, values: np.ndarray):
        """
        参数:
            values: 相位值数组,shape = (N,) 或 (N, m),m 为分量数
        Args:
            values: Phase value array, shape = (N,) for single component or (N, m) for m multi-component system
        """
        # === 自洽性验证:相位值范围 | Self-consistency check: all phases bounded to [0, 2π) ===
        if np.any(values < 0) or np.any(values >= 2 * np.pi):
            raise ValueError(
                "All phase values must be in [0, 2π). "
                "Phase closure requires values on the unit circle."
            )
        
        self.values = values
        self.N = values.shape[0]
        self.num_components = 1 if values.ndim == 1 else values.shape[1]
    
    def __getitem__(self, idx):
        """索引取值 | Index access to phase value at specified vertex"""
        return self.values[idx]
    
    def __len__(self):
        """返回顶点总数 | Return total count of vertices in this phase field"""
        return self.N
    
    def get_as_complex(self) -> np.ndarray:
        """返回复数表示 e^{iφ} | Return complex unit circle representation e^{iφ} of phase field"""
        return np.exp(1j * self.values)
    
    def unwrap_along_path(self, path: List[int]) -> np.ndarray:
        """沿路径解缠相位(用于计算拓扑荷) | Unwrap phase values along a closed cycle for topological charge calculation"""
        phases = np.array([self.values[i] for i in path])
        return np.unwrap(phases)