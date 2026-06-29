# generativism/prover/proof_trace.py
"""证明流程追踪结构化数据容器
Structured data container for proof evolution trace records
"""

from typing import List, Dict, Set, Optional
from dataclasses import dataclass, field


@dataclass
class AxiomSupport:
    """
    单一定理对应的公理支撑依赖记录。
    Dependency record storing axiom basis for a single derived theorem.
    
    记录一个定理可由哪一组公理经逻辑推导得到。
    Documents which set of core axioms can logically deduce the target theorem.
    """
    theorem_name: str                          # 目标定理名称 | Name of target derived theorem
    axiom_combination: Set[str] = field(default_factory=set)  # 支撑该定理的全部公理集合 | Complete set of supporting foundational axioms
    derivation_path: List[str] = field(default_factory=list)  # 从公理到定理的完整推导链路 | Full logical deduction chain from axiom to theorem
    confidence: float = 1.0                    # 推导置信系数（1.0代表严格形式化证明）| Deduction confidence score (1.0 = rigorous formal proof)
    is_direct: bool = True                     # 是否为公理直接一步推导（非多级间接推导）| Flag for direct single-step derivation (not multi-stage indirect deduction)


@dataclass
class ProofTrace:
    """
    完整全局证明追踪记录。
    Full global proof trace log container.
    
    从演化收敛输出的拓扑签名反向溯源提取整套公理依赖支撑信息。
    Backward trace all axiom dependency support extracted from converged evolution topological signature.
    """
    # 底层原始演化输出结果对象 | Raw underlying evolution result data object
    evolution_result: Optional[Dict] = None
    
    # 演化流程中实际启用、生效的全部定理节点 | All theorem vertices activated and utilized during evolution
    activated_theorems: List[str] = field(default_factory=list)
    
    # 每条定理对应的公理支撑依赖条目列表 | List of axiom dependency records for every activated theorem
    axiom_supports: List["AxiomSupport"] = field(default_factory=list)
    
    # 去重后全部唯一公理组合 | Distinct unique axiom basis sets after deduplication
    unique_axiom_sets: List[Set[str]] = field(default_factory=list)
    
    # 全部完整公理-定理推导链路 | All complete axiom-to-theorem logical derivation paths
    derivation_paths: List[List[str]] = field(default_factory=list)
    
    # 证明完整性标记：所有激活定理均存在有效公理支撑 | Proof completeness flag: every activated theorem has valid axiom support basis
    is_complete: bool = False
    
    def get_axiom_coverage(self) -> Dict[str, int]:
        """
        统计每条基础公理在整套证明中被引用的总次数。
        Count total reference occurrences of each core axiom across full proof trace.
        
        返回:
            键值对字典 {公理名称: 引用计数}
        Returns:
            Dictionary mapping axiom name to its total reference count
        """
        coverage = {}
        for support in self.axiom_supports:
            for axiom in support.axiom_combination:
                coverage[axiom] = coverage.get(axiom, 0) + 1
        return coverage
    
    def get_theorems_without_support(self) -> List[str]:
        """筛选无任何公理支撑、无法完成严格推导的定理列表 | Filter list of theorems lacking valid axiom support basis (cannot be rigorously deduced)"""
        supported = set()
        for support in self.axiom_supports:
            if support.axiom_combination:
                supported.add(support.theorem_name)
        return [t for t in self.activated_theorems if t not in supported]
    
    def to_dict(self) -> dict:
        """将完整证明追踪记录序列化导出为标准字典 | Serialize full proof trace record into standard dictionary format"""
        return {
            'activated_theorems': self.activated_theorems,
            'axiom_supports': [
                {
                    'theorem': s.theorem_name,
                    'axioms': list(s.axiom_combination),
                    'path': s.derivation_path,
                    'confidence': s.confidence,
                }
                for s in self.axiom_supports
            ],
            'is_complete': self.is_complete,
            'axiom_coverage': self.get_axiom_coverage(),
        }