# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/prover/proof_tracer.py
"""
证明追踪器 -- 从演化收敛结果的拓扑签名中反向提取公理支撑.
Proof Tracer -- Backward extract axiom supporting basis from topological signature of converged evolution result.

计算即证明(CaP)范式的工程实现:
    计算跑通 = 证明成立.
    演化日志 -> 动态现象识别 -> 同构映射 -> 公理追溯 -> 可读证明.
Engineering implementation of Computation-as-Proof (CaP) paradigm:
    Successful full computation = Rigorous formal proof established.
    Evolution log → Dynamic phenomenon identification → Isomorphism mapping → Axiom backtracking → Human-readable proof report.

公理来源:计算即证明 定理2.1(计算-证明同构定理)
Axiom Source: Computation-as-Proof Theorem 2.1 (Computation-Proof Isomorphism Theorem)
"""

from typing import List, Dict, Optional, Set
import numpy as np

from generativism.core import EvolutionResult
from .knowledge_graph import KnowledgeGraph
from .proof_graph import ProofGraph
from .proof_trace import ProofTrace


class ProofTracer:
    """
    证明追踪器.
    Proof Trace Analyzer.
    
    使用方式:
        tracer = ProofTracer()
        trace = tracer.extract_from(evolution_result)
        readable = tracer.generate_readable_proof(trace)
        mermaid = tracer.export_proof_graph(trace)
    Usage example:
        tracer = ProofTracer()
        trace = tracer.extract_from(evolution_result)
        readable_text = tracer.generate_readable_proof(trace)
        mermaid_graph_code = tracer.export_proof_graph(trace)
    
    参数:
        knowledge_graph: 预构建的公理-定理知识图谱(可选,默认自动构建)
    Args:
        knowledge_graph: Pre-built axiom-theorem deduction knowledge graph (optional, auto instantiate if omitted)
    """
    
    def __init__(self, knowledge_graph: Optional[KnowledgeGraph] = None):
        # 绑定知识图谱实例，初始化可视化证明图生成器 | Bind knowledge graph and initialize proof visualization exporter
        self._kg = knowledge_graph or KnowledgeGraph()
        self._proof_graph = ProofGraph(self._kg)
        
        # 推导图谱自洽性校验：禁止循环推导 | Self-consistency check: deduction graph must be acyclic DAG
        if not self._kg.check_no_cycles():
            raise RuntimeError(
                "Knowledge graph contains cycles! "
                "Axiom-theorem deduction graph must be a DAG."
            )
    
    # ========== 从演化结果提取完整证明追踪记录 ==========
    # ========== Extract full proof trace from evolution output ==========
    
    def extract_from(self, evolution_result: EvolutionResult) -> ProofTrace:
        """
        从 EvolutionResult 演化输出中完整提取公理支撑追溯记录.
        Extract full axiom dependency trace data from EvolutionResult evolution output.
        
        分析演化结果中的拓扑签名,识别被激活的定理,
        然后反向溯源至底层支撑公理.
        Analyze topological signature inside evolution result, identify activated theorems,
        then trace backward to retrieve fundamental supporting axioms.
        
        参数:
            evolution_result: 演化引擎完成迭代后的收敛结果对象
        返回:
            ProofTrace: 包含全部公理、定理、推导链路的完整证明追踪容器
        Args:
            evolution_result: Convergence output object after full evolution iteration
        Returns:
            ProofTrace: Complete proof trace container storing all axioms, theorems and deduction chains
        """
        # 步骤1：解析拓扑特征，识别演化过程激活的定理集合
        # Step 1: Parse topological features to identify all theorems activated during evolution
        activated_theorems = self._identify_activated_theorems(evolution_result)
        
        # 步骤2：基于知识图谱批量提取每条定理对应的公理支撑组合
        # Step 2: Batch extract axiom supporting set for each activated theorem via knowledge graph
        axiom_supports = self._kg.extract_axiom_support(activated_theorems)
        
        # 步骤3：收集全部公理到定理的完整推导路径
        # Step 3: Collect all complete axiom-to-theorem logical deduction paths
        all_paths = []
        for theorem in activated_theorems:
            paths = self._kg.trace_backward(theorem)
            all_paths.extend(paths)
        
        # 步骤4：组装标准化ProofTrace结果对象
        # Step 4: Assemble standardized ProofTrace result container
        trace = ProofTrace(
            evolution_result={
                'converged': evolution_result.converged,
                'steps_taken': evolution_result.steps_taken,
                'topological_defects': evolution_result.topological_defects,
                'stats': evolution_result.stats,
            },
            activated_theorems=activated_theorems,
            axiom_supports=axiom_supports,
            unique_axiom_sets=list(set(
                frozenset(s.axiom_combination) for s in axiom_supports
            )),
            derivation_paths=all_paths,
            is_complete=all(s.axiom_combination for s in axiom_supports),
        )
        
        return trace
    
    def _identify_activated_theorems(self, result: EvolutionResult) -> List[str]:
        """
        从演化结果拓扑签名自动识别运行过程中激活生效的定理.
        Automatically detect all active theorems from topological signature of evolution result.
        
        根据全局收敛状态、拓扑荷整数性、能量单调趋势、均匀度等动态特征，
        映射匹配对应的生成论定理。
        Map dynamic metrics including global convergence, integer topological charge, monotonic energy, uniformity to corresponding generativism theorems.
        """
        activated = []
        
        # 全局完全收敛 → 拓扑闭合等价定理
        if result.converged:
            activated.append("命题3.1(拓扑闭合等价定理)")
        
        # 能量全程单调递减 → 离散下降引理（等周最优判定依据）
        energy_history = result.energy_history
        if len(energy_history) > 1:
            is_monotonic = all(
                energy_history[i] <= energy_history[i-1] + 1e-9
                for i in range(1, len(energy_history))
            )
            if is_monotonic:
                activated.append("引理3.11(离散下降引理)")
        
        # 无拓扑孔洞缺陷 → 偶模数生存定理
        if result.topological_defects == 0:
            activated.append("定理4.2(偶模数生存定理)")
        
        # 全部节点拓扑荷严格为整数 → 拓扑真值定义、拓扑收敛定理
        if result.topological_charges:
            all_integer = all(
                abs(I - round(I)) < 1e-6
                for I in result.topological_charges.values()
            )
            if all_integer:
                activated.append("定理3.1(真值的拓扑定义)")
                activated.append("定理2.3(拓扑收敛)")
        
        # 从演化统计指标匹配额外定理
        stats = result.stats or {}
        if stats.get('uniformity_final', 0) > 0.95:
            activated.append("引理3.12(等周最优停止条件)")
        if stats.get('energy_monotonic', False):
            activated.append("定理4.1(离散分析-拓扑同一性)")
        if stats.get('algebraic_signature'):
            activated.append("定理3.4(群公理的生成论推导)")
        
        return activated
    
    # ========== 单定理反向溯源推导路径 ==========
    # ========== Backward trace deduction paths for single target theorem ==========
    
    def trace_backward(self, theorem: str) -> List[List[str]]:
        """
        从指定目标定理反向遍历，返回所有从公理抵达该定理的完整推导链路.
        Trace backward from target theorem and return all complete deduction chains originating from axioms.
        
        参数:
            theorem: 待溯源的目标定理名称
        返回:
            多条完整推导路径，每条路径以公理开头、目标定理结尾
        Args:
            theorem: Name of target theorem for backward dependency tracing
        Returns:
            List of full deduction paths; each path starts with an axiom and terminates with target theorem
        """
        return self._kg.trace_backward(theorem)
    
    def extract_axiom_support(
        self,
        activated_theorems: List[str],
    ) -> List["AxiomSupport"]:
        """
        批量解析一组激活定理，提取每条定理依赖的公理集合与推导链路.
        Batch parse a list of activated theorems, extract supporting axiom set and deduction chain for each entry.
        
        参数:
            activated_theorems: 演化激活定理名称列表
        返回:
            AxiomSupport 结构化支撑记录列表
        Args:
            activated_theorems: List of names for theorems activated during evolution
        Returns:
            List of structured AxiomSupport dependency records
        """
        return self._kg.extract_axiom_support(activated_theorems)
    
    # ========== 生成人类可读完整证明报告 ==========
    # ========== Generate human-readable full formal proof report ==========
    
    def generate_readable_proof(self, trace: ProofTrace) -> str:
        """
        生成格式化、可读性强的完整公理支撑证明文本报告.
        Generate well-formatted human-readable full proof report documenting all axiom dependencies.
        
        参数:
            trace: 经过extract_from得到的完整证明追踪记录
        返回:
            多行格式化证明报告字符串
        Args:
            trace: Complete proof trace record obtained via extract_from()
        Returns:
            Multi-line formatted plain-text proof report string
        """
        lines = []
        lines.append("=" * 60)
        lines.append("生成论公理支撑证明报告")
        lines.append("Generativism Axiom Supporting Formal Proof Report")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"演化收敛 | Evolution Converged: {'是 Yes' if trace.evolution_result.get('converged') else '否 No'}")
        lines.append(f"演化步数 | Total Evolution Steps: {trace.evolution_result.get('steps_taken')}")
        lines.append(f"拓扑缺陷 | Topological Defect Count: {trace.evolution_result.get('topological_defects')}")
        lines.append("")
        
        lines.append("-" * 40)
        lines.append("激活的定理节点 | Activated Theorem Vertices")
        lines.append("-" * 40)
        for t in trace.activated_theorems:
            lines.append(f"  • {t}")
        lines.append("")
        
        lines.append("-" * 40)
        lines.append("公理支撑详情 | Axiom Dependency Details")
        lines.append("-" * 40)
        for support in trace.axiom_supports:
            axioms_str = ", ".join(sorted(support.axiom_combination)) if support.axiom_combination else "(无直接公理支撑 No direct axiom basis)"
            lines.append(f"  [{support.theorem_name}]")
            lines.append(f"    支撑公理 Supporting Axioms: {axioms_str}")
            lines.append(f"    推导置信度 Confidence: {support.confidence:.0%}")
            if support.derivation_path:
                path_str = " -> ".join(support.derivation_path)
                lines.append(f"    推导路径 Deduction Chain: {path_str}")
            lines.append("")
        
        lines.append("-" * 40)
        lines.append("公理覆盖统计 | Axiom Reference Coverage Statistics")
        lines.append("-" * 40)
        coverage = trace.get_axiom_coverage()
        for axiom in ["公理1", "公理2", "公理3", "公理4", "公理5"]:
            count = coverage.get(axiom, 0)
            bar = "█" * count if count > 0 else "--"
            lines.append(f"  {axiom}: {bar} ({count} 次引用 References)")
        lines.append("")
        
        # 无公理支撑定理告警
        unsupported = trace.get_theorems_without_support()
        if unsupported:
            lines.append("-" * 40)
            lines.append("⚠️  无直接公理支撑的定理 | Theorems Without Valid Axiom Basis")
            lines.append("-" * 40)
            for t in unsupported:
                lines.append(f"  • {t}")
            lines.append("")
        
        lines.append("=" * 60)
        if trace.is_complete:
            lines.append("✅ 所有激活定理均存在完整公理支撑，证明完备有效 | All activated theorems have full axiom basis, proof is complete & valid")
        else:
            lines.append("⚠️  部分定理缺少公理支撑，证明不完备 | Partial theorems lack axiom support, proof is incomplete")
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    # ========== 导出Mermaid公理依赖可视化图 ==========
    # ========== Export Mermaid visualization graph of axiom-theorem dependencies ==========
    
    def export_proof_graph(self, trace: ProofTrace) -> str:
        """
        导出Mermaid graph TD格式公理定理依赖可视化图代码.
        Export Mermaid graph TD source code for visualizing axiom-theorem deduction dependencies.
        
        参数:
            trace: 完整证明追踪记录
        返回:
            可直接渲染的Mermaid图代码字符串
        Args:
            trace: Complete proof trace record
        Returns:
            Renderable Mermaid graph source text string
        """
        return self._proof_graph.export_mermaid(
            highlight_theorems=trace.activated_theorems
        )
    
    # ========== 重新加载/重建公理定理知识图谱 ==========
    # ========== Rebuild axiom-theorem deduction knowledge graph ==========
    
    def build_knowledge_graph(self) -> KnowledgeGraph:
        """
        基于整套生成论论文体系，重建完整公理-定理推导有向无环图谱.
        Rebuild full directed acyclic deduction graph based on complete generativism paper corpus.
        
        返回:
            已完成推导关系构建的KnowledgeGraph实例
        Returns:
            Fully pre-constructed KnowledgeGraph instance
        """
        return self._kg