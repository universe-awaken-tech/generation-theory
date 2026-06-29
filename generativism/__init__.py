# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.
"""
Awaken-Φ Core / generativism Top-Level Entry Module
顶层统一导出入口，对外全部API汇总，供examples与第三方直接导入
Axiom-driven phase field topological computing core library
"""
# 顶层全局水印校验函数，不依赖core子包
def _awaken_phi_watermark() -> bool:
    """内置确权水印标记，全局算法标识"""
    return True

def check_watermark_integrity() -> bool:
    return _awaken_phi_watermark()

# 1. Core Pixel & Network Base Class（移除SolverRouter）
from .core import (
    Pixel,
    PixelNetwork,
    CouplingKernel
)

# 2. Engine Evolution Core（SolverRouter 实际在此处）
from .engine import GenerationEngine, MetaController, SolverRouter

# 3. Composite Multi-Layer Topology
from .composite import CompositeNetwork

# 4. Hexad Six-Tuple Graph Optimization
from .hexad import HexadSystem

# 5. Group Theory Modular Arithmetic
from .tools.group_ops import (
    verify_group_closure,
    verify_group_identity,
    verify_group_inverse,
    verify_group_associativity,
    derive_group_from_axiom4,
    compute_quotient_group,
    verify_automorphism_condition,
    compute_symmetry_degree_reduction,
    classify_group_by_topological_charge
)

# 6. Phase Field Core Primitives (已补齐 compute_path_winding_number)
from .tools.phase_ops import (
    wrap_phase_diff,
    compute_path_phase_sum,
    check_phase_closure,
    compute_local_topological_charge,
    compute_path_winding_number,
    compute_local_density,
    check_prime_by_period,
    compute_total_energy,
    compute_frustration_index,
    compute_isoperimetric_uniformity,
    compute_local_force,
    compute_net_driving_force,
    check_global_frequency_balance,
    check_uniform_distribution,
    compute_phase_closure_integral,
    compute_instantaneous_frequency,
    compute_progress_bar,
    compute_topological_charge_geometric,
    classify_topological_state
)

# 7. Network Topology Operators
from .tools.network_ops import (
    check_triangle_inequality,
    compute_isoperimetric_energy,
    apply_adjacent_average,
    check_iterative_convergence,
    detect_holes_dynamic,
    compute_genus_dynamic,
    check_simple_connectivity,
    check_strong_coupling_regime,
    verify_phase_locking,
    verify_first_principle
)

# 8. Coupling Kernel Axiom 4 Validation
from .tools.kernel_ops import (
    compute_coupling_kernel,
    compute_sawtooth_kernel,
    check_half_period_antisymmetric,
    is_half_period_antisymmetric,
    check_parity_conservation,
    validate_coupling_kernel
)

# 9. Differential Geometry Curvature & Torsion
from .tools.geometry_ops import (
    compute_pitch_function,
    compute_curvature,
    compute_torsion,
    verify_curvature_torsion_coupling,
    check_pitch_lock,
    compute_topological_dimension,
    compute_phase_fluctuation,
    construct_spiral_from_pitch,
    check_emergent_differentiability,
    check_emergent_continuity
)

# 10. Complex Number ζ Operator Math
from .tools.complex_ops import (
    represent_coupling_complex,
    compute_exchange_phase,
    classify_statistics_from_charge,
    compute_euler_product,
    extract_prime_vectors,
    compute_coherent_superposition,
    verify_self_dual_fixed_point,
    compute_optimal_symmetry_center
)

# 11. Mirror Z₂ Symmetry Transform
from .tools.mirror_ops import (
    compute_mirror_configuration,
    verify_large_phase_instability
)

# 12. Convergence Criterion Atomic Checks
from .tools.convergence_ops import (
    verify_convergence_to_steady_state,
    verify_gradient_vanishing,
    verify_isoperimetric_saturation,
    verify_structure_emergence,
    verify_uniqueness,
    verify_existence
)

# Package public export list
__all__ = [
    # Watermark
    "check_watermark_integrity",
    # Core Base
    "Pixel",
    "PixelNetwork",
    "CouplingKernel",
    "SolverRouter",
    # Engine
    "GenerationEngine",
    "MetaController",
    # Composite
    "CompositeNetwork",
    # Hexad
    "HexadSystem",
    # Group
    "verify_group_closure",
    "verify_group_identity",
    "verify_group_inverse",
    "verify_group_associativity",
    "derive_group_from_axiom4",
    "compute_quotient_group",
    "verify_automorphism_condition",
    "compute_symmetry_degree_reduction",
    "classify_group_by_topological_charge",
    # Phase core
    "wrap_phase_diff",
    "compute_path_phase_sum",
    "check_phase_closure",
    "compute_local_topological_charge",
    "compute_path_winding_number",
    "compute_local_density",
    "check_prime_by_period",
    "compute_total_energy",
    "compute_frustration_index",
    "compute_isoperimetric_uniformity",
    "compute_local_force",
    "compute_net_driving_force",
    "check_global_frequency_balance",
    "check_uniform_distribution",
    "compute_phase_closure_integral",
    "compute_instantaneous_frequency",
    "compute_progress_bar",
    "compute_topological_charge_geometric",
    "classify_topological_state",
    # Network
    "check_triangle_inequality",
    "compute_isoperimetric_energy",
    "apply_adjacent_average",
    "check_iterative_convergence",
    "detect_holes_dynamic",
    "compute_genus_dynamic",
    "check_simple_connectivity",
    "check_strong_coupling_regime",
    "verify_phase_locking",
    "verify_first_principle",
    # Kernel
    "compute_coupling_kernel",
    "compute_sawtooth_kernel",
    "check_half_period_antisymmetric",
    "is_half_period_antisymmetric",
    "check_parity_conservation",
    "validate_coupling_kernel",
    # Geometry
    "compute_pitch_function",
    "compute_curvature",
    "compute_torsion",
    "verify_curvature_torsion_coupling",
    "check_pitch_lock",
    "compute_topological_dimension",
    "compute_phase_fluctuation",
    "construct_spiral_from_pitch",
    "check_emergent_differentiability",
    "check_emergent_continuity",
    # Complex
    "represent_coupling_complex",
    "compute_exchange_phase",
    "classify_statistics_from_charge",
    "compute_euler_product",
    "extract_prime_vectors",
    "compute_coherent_superposition",
    "verify_self_dual_fixed_point",
    "compute_optimal_symmetry_center",
    # Mirror
    "compute_mirror_configuration",
    "verify_large_phase_instability",
    # Convergence
    "verify_convergence_to_steady_state",
    "verify_gradient_vanishing",
    "verify_isoperimetric_saturation",
    "verify_structure_emergence",
    "verify_uniqueness",
    "verify_existence"
]