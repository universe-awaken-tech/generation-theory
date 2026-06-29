# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# -*- coding: utf-8 -*-
"""
Awaken-Φ Core -- Generativism Foundational Mathematics Library
群论工具模块：面向相位场拓扑计算的有限加法群算子库
零外部超参数、公理驱动、拓扑链路可完整溯源
Group Theory Tool Module dedicated to phase field topological computing
Zero external hyperparameters. Axiom-driven. Topologically traceable.
"""
import numpy as np
from typing import List, Set, Dict, Optional

# 正式导入 AxiomSupport，移除临时占位代码
from generativism.prover.proof_trace import AxiomSupport
from generativism.tools import compute_local_topological_charge


def verify_group_closure(elements: List[int], q: int) -> bool:
    """
    验证模q加法群闭包公理：任意两元素加法模q结果仍属于集合。
    Verify additive group closure modulo q.
    All pairwise addition results must stay within element set after modulo reduction.
    
    公理来源：公理4 对称代数约束
    Axiom Source: Axiom 4 Symmetry Algebra Constraints
    复杂度：O(N²)
    Computational Complexity: O(N²)
    """
    elem_set = set(elements)
    for a in elements:
        for b in elements:
            res = (a + b) % q
            if res not in elem_set:
                return False
    return True


def verify_group_identity(elements: List[int], q: int) -> Optional[int]:
    """
    查找加法单位元e：满足 ∀x, (e + x) mod q = x。无单位元返回None。
    Find additive identity element e where (e + x) mod q = x holds for all x.
    Return identity value if exists, return None otherwise.
    
    公理来源：公理4 对称代数约束
    Axiom Source: Axiom 4 Symmetry Algebra Constraints
    复杂度：O(N²)
    Computational Complexity: O(N²)
    """
    elem_set = set(elements)
    for candidate in elements:
        valid = True
        for x in elements:
            if (candidate + x) % q != x:
                valid = False
                break
        if valid:
            return candidate
    return None


def verify_group_inverse(elements: List[int], q: int) -> Optional[Dict[int, int]]:
    """
    校验群逆元存在性：每个元素均存在集合内加法逆元。
    全部存在则返回{元素:逆元}映射，存在缺失逆元返回None。
    Check every element has additive inverse inside the set.
    Return inverse mapping dict if all inverses exist, return None if any inverse missing.
    
    公理来源：公理4 对称代数约束
    Axiom Source: Axiom 4 Symmetry Algebra Constraints
    复杂度：O(N²)
    Computational Complexity: O(N²)
    """
    elem_set = set(elements)
    inv_map = {}
    identity = verify_group_identity(elements, q)
    if identity is None:
        return None
    for x in elements:
        found = False
        for y in elements:
            if (x + y) % q == identity:
                inv_map[x] = y
                found = True
                break
        if not found:
            return None
    return inv_map


def verify_group_associativity(elements: List[int], q: int) -> bool:
    """
    加法结合律校验：(a+b)+c ≡ a+(b+c) (mod q)。
    整数模加法天然满足结合律，保留标准群论统一接口用于完备性校验。
    Verify additive associativity (a+b)+c = a+(b+c) mod q.
    Integer modulo addition always satisfies associativity; reserved for standard group API completeness.
    
    公理来源：公理4 对称代数完备条件
    Axiom Source: Axiom 4 Symmetry Algebra Completeness Condition
    复杂度：O(N³)
    Computational Complexity: O(N³)
    """
    for a in elements:
        for b in elements:
            for c in elements:
                left = ((a + b) % q + c) % q
                right = (a + (b + c) % q) % q
                if left != right:
                    return False
    return True


def derive_group_from_axiom4(q: int, kernel_coupling_range: int) -> List[int]:
    """
    由生成论公理4耦合约束直接推导有限加法群元素集合。
    参数：
        q：相位空间模数
        kernel_coupling_range：耦合核支持的最大偏移量
    返回：满足闭包的模q加法群元素列表
    
    Derive finite additive group set directly from Generativism Axiom 4 coupling constraints.
    Args:
        q: modulus of phase space
        kernel_coupling_range: maximum coupling offset supported by kernel
    Returns:
        List of group elements closed under modulo q addition
    
    公理来源：公理4 半周期反对称耦合群构造定理
    Axiom Source: Axiom 4 Half-Period Antisymmetric Coupling Group Construction Theorem
    复杂度：O(N²)（内部调用闭包校验）
    Computational Complexity: O(N²) (contains internal closure check)
    """
    group_elements = list(range(0, kernel_coupling_range + 1))
    valid_set = []
    for val in group_elements:
        if val < q:
            valid_set.append(val)
    # 校验子集满足群闭包条件
    if verify_group_closure(valid_set, q):
        return valid_set
    # 子集不满足闭包时降级返回完整模q加法群
    # Fallback full group if small subset fails closure property
    return list(range(q))


def compute_quotient_group(elements: List[int], normal_subgroup: List[int], q: int) -> List[List[int]]:
    """
    基于模q加法群计算商群 G / N，输出全部左陪集。
    参数：
        elements：完整母群元素列表
        normal_subgroup：正规子群N
        q：模数
    返回：陪集列表，每个陪集为整数列表
    
    Compute quotient group G / N based on additive modulo q group.
    Args:
        elements: full group element list
        normal_subgroup: normal subgroup N
        q: modulus
    Returns:
        List of cosets, each coset is a sorted list of integers
    
    公理来源：L3层非阿贝尔涌现 引理2.3
    Axiom Source: Layer L3 Non-Abelian Emergence Lemma 2.3
    复杂度：O(N·|N|)
    Computational Complexity: O(N · size of normal subgroup)
    """
    elem_set = set(elements)
    sub_set = set(normal_subgroup)
    cosets = []
    used = set()

    for g in elements:
        if g in used:
            continue
        # 构造左陪集 g + N
        # Build left coset g + N
        coset = []
        for n in normal_subgroup:
            val = (g + n) % q
            if val in elem_set:
                coset.append(val)
        coset = sorted(list(set(coset)))
        for v in coset:
            used.add(v)
        cosets.append(coset)
    return cosets


def verify_automorphism_condition(elements: List[int], mapping: Dict[int, int], q: int) -> bool:
    """
    校验群自同构同态条件：f(a+b) ≡ f(a)+f(b) (mod q)，同时映射为双射。
    Verify mapping satisfies group automorphism homomorphism rule: f(a+b) = f(a)+f(b) mod q, with bijectivity.
    Args:
        elements: full group element list
        mapping: element transform dict x -> f(x)
        q: modulus
    Returns:
        True if valid automorphism mapping
    
    公理来源：动态群论 定理3.4（对称自同构涌现）
    Axiom Source: Dynamic Group Theory Theorem 3.4 (Symmetry Automorphism Emergence)
    复杂度：O(N²)
    Computational Complexity: O(N²)
    """
    # 先校验映射覆盖全部元素，无缺失
    if set(mapping.keys()) != set(elements):
        return False
    # 校验映射为双射
    if len(set(mapping.values())) != len(elements):
        return False
    for a in elements:
        for b in elements:
            ab = (a + b) % q
            fab = mapping[ab]
            fa_fb = (mapping[a] + mapping[b]) % q
            if fab != fa_fb:
                return False
    return True


def compute_symmetry_degree_reduction(
    elements: List[int],
    automorphism_mappings: List[Dict[int, int]],
    q: int
) -> float:
    """
    生成论专用对称压缩度计算（区别于传统群论轨道计数）：
    统计自同构群作用下轨道数量，计算拓扑维度压缩系数。
    取值区间0~1，数值越大代表对称带来的维度压缩越强。
    
    Generativism dedicated symmetry reduction calculator (not traditional group theory).
    Calculate effective dimension reduction brought by phase automorphism symmetry group.
    Args:
        elements: phase group elements modulo q
        automorphism_mappings: all valid automorphism maps of the additive group
        q: phase modulus
    Returns:
        Symmetry reduction factor (0 ~ 1), larger value = stronger symmetry compression
    
    公理来源：L2层交叉融合 定理5.1（双重签名同构压缩）
    Axiom Source: Layer L2 Cross Fusion Theorem 5.1 (Dual Signature Isomorphism Compression)
    复杂度：O(K·N)，K为自同构映射数量
    Computational Complexity: O(K·N), K = number of automorphism mappings
    """
    if not automorphism_mappings or len(elements) == 0:
        return 0.0

    orbit_set = set()
    for elem in elements:
        orbit = []
        for auto_map in automorphism_mappings:
            mapped_val = auto_map.get(elem, elem) % q
            orbit.append(mapped_val)
        orbit_key = tuple(sorted(set(orbit)))
        orbit_set.add(orbit_key)

    original_dim = len(elements)
    symmetric_dim = len(orbit_set)
    if original_dim == 0:
        return 0.0
    reduction_factor = 1.0 - (symmetric_dim / original_dim)
    return round(reduction_factor, 6)


def classify_group_by_topological_charge(
    elements: List[int],
    q: int,
    pixel_neighbor_map: Dict[int, List[int]]
) -> Dict[int, List[int]]:
    """
    生成论定制群元素分类：依据局部拓扑荷对群元素进行等价类划分。
    非标准抽象群分类，面向相位流形拓扑动力学场景。
    
    Generativism custom group classification: partition group elements by their local topological charge.
    Not standard abstract group classification, oriented to phase field manifold topology.
    Args:
        elements: Mod-q additive group elements
        q: Phase modulus
        pixel_neighbor_map: Neighbor adjacency mapping of pixel network
    Returns:
        Dict: key = rounded topological charge value, value = list of group elements with this charge
    
    公理来源：算子流 Sec.5.3 自旋-统计拓扑分类
    Axiom Source: Operator Flow Section 5.3 Spin-Statistics Topological Classification
    复杂度：O(N·deg)，deg为平均邻域数量
    Computational Complexity: O(N·average neighbor degree)
    """
    charge_class = {}
    for elem in elements:
        neighbors = pixel_neighbor_map.get(elem, [])
        charge = compute_local_topological_charge(elem, elements, neighbors, q)
        charge_key = round(charge, 4)
        if charge_key not in charge_class:
            charge_class[charge_key] = []
        charge_class[charge_key].append(elem)
    return charge_class