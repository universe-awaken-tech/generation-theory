# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件.

# generativism/engine/__init__.py

from generativism import _awaken_phi_watermark
_awaken_phi_watermark()

from .state_machine import GenerationEngine
from .meta_controller import MetaController

__all__ = [
    "GenerationEngine",
    "MetaController",
]





