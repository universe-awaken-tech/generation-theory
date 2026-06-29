# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Cosmic Awakening Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。

# generativism/tools/__init__.py

from generativism import _awaken_phi_watermark
_awaken_phi_watermark()

from .phase_ops import (
    wrap_phase_diff,
    check_phase_closure,
    compute_path_phase_sum,
    compute_local_topological_charge,
    compute_path_winding_number,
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
    compute_local_density,
    classify_topological_state,
    check_prime_by_period,
)
from .kernel_ops import (
    compute_coupling_kernel,
    check_half_period_antisymmetric,
    check_parity_conservation,
    compute_sawtooth_kernel,
    is_half_period_antisymmetric,
    validate_coupling_kernel,
)
from .network_ops import (
    check_triangle_inequality,
    compute_isoperimetric_energy,
    apply_adjacent_average,
    check_iterative_convergence,
    detect_holes_dynamic,
    compute_genus_dynamic,
    check_simple_connectivity,
    check_strong_coupling_regime,
    verify_phase_locking,
    verify_first_principle,
)
from .geometry_ops import (
    compute_pitch_function,
    compute_curvature,
    compute_torsion,
    verify_curvature_torsion_coupling,
    check_pitch_lock,
    compute_topological_dimension,
    compute_phase_fluctuation,
    construct_spiral_from_pitch,
    check_emergent_differentiability,
    check_emergent_continuity,
)
from .complex_ops import (
    represent_coupling_complex,
    compute_exchange_phase,
    classify_statistics_from_charge,
    compute_euler_product,
    extract_prime_vectors,
    compute_coherent_superposition,
    verify_self_dual_fixed_point,
    compute_optimal_symmetry_center,
)
from .group_ops import (
    verify_group_closure,
    verify_group_identity,
    verify_group_inverse,
    verify_group_associativity,
    derive_group_from_axiom4,
    compute_quotient_group,
    verify_automorphism_condition,
    compute_symmetry_degree_reduction,
    classify_group_by_topological_charge,
)
from .mirror_ops import (
    compute_mirror_configuration,
    verify_large_phase_instability,
)
from .convergence_ops import (
    verify_convergence_to_steady_state,
    verify_gradient_vanishing,
    verify_isoperimetric_saturation,
    verify_structure_emergence,
    verify_uniqueness,
    verify_existence,
    verify_completeness,
    check_local_optimum_trap,
)

__all__ = [
    # phase_ops
    "wrap_phase_diff",
    "check_phase_closure",
    "compute_path_phase_sum",
    "compute_local_topological_charge",
    "compute_path_winding_number",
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
    "compute_local_density",
    "classify_topological_state",
    "check_prime_by_period",
    # kernel_ops
    "compute_coupling_kernel",
    "check_half_period_antisymmetric",
    "check_parity_conservation",
    "compute_sawtooth_kernel",
    "is_half_period_antisymmetric",
    "validate_coupling_kernel",
    # network_ops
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
    # geometry_ops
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
    # complex_ops
    "represent_coupling_complex",
    "compute_exchange_phase",
    "classify_statistics_from_charge",
    "compute_euler_product",
    "extract_prime_vectors",
    "compute_coherent_superposition",
    "verify_self_dual_fixed_point",
    "compute_optimal_symmetry_center",
    # group_ops
    "verify_group_closure",
    "verify_group_identity",
    "verify_group_inverse",
    "verify_group_associativity",
    "derive_group_from_axiom4",
    "compute_quotient_group",
    "verify_automorphism_condition",
    "compute_symmetry_degree_reduction",
    "classify_group_by_topological_charge",
    # mirror_ops
    "compute_mirror_configuration",
    "verify_large_phase_instability",
    # convergence_ops
    "verify_convergence_to_steady_state",
    "verify_gradient_vanishing",
    "verify_isoperimetric_saturation",
    "verify_structure_emergence",
    "verify_uniqueness",
    "verify_existence",
    "verify_completeness",
    "check_local_optimum_trap",
]