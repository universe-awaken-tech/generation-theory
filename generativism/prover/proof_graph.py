# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/prover/proof_graph.py
"""证明图导出工具 -- 生成Mermaid语法公理定理依赖可视化图
Proof Graph Exporter -- Generate Mermaid syntax graph for axiom & theorem dependency visualization
"""

from typing import List, Dict
from .knowledge_graph import KnowledgeGraph


class ProofGraph:
    """
    证明可视化图导出器.
    Proof visualization graph exporter.
    
    依托公理定理知识图谱，生成标准 Mermaid TD 有向图文本用于文档可视化.
    Generate standard Mermaid top-down directed graph text from axiom-theorem knowledge graph for document visualization.
    """
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        """
        参数:
            knowledge_graph: 已构建完成的公理定理知识图谱实例
        Args:
            knowledge_graph: Fully constructed axiom-theorem KnowledgeGraph instance
        """
        self._kg = knowledge_graph
    
    def export_mermaid(self, highlight_theorems: List[str] = None) -> str:
        """
        导出完整 Mermaid graph TD 格式字符串，包含公理、定理与全部推导边.
        Export full Mermaid graph TD formatted string containing all axioms, theorems and deduction edges.
        
        参数:
            highlight_theorems: 需要高亮标记的定理列表（演化流程中激活使用的定理）
        返回:
            完整可直接渲染的 Mermaid 图代码字符串
        Args:
            highlight_theorems: List of target theorems to mark with highlight style (activated during proof evolution)
        Returns:
            Complete renderable Mermaid graph code text block
        """
        lines = ["```mermaid", "graph TD"]
        
        # 绘制全部公理节点 | Render all axiom vertex nodes
        axioms = self._kg.get_all_axioms()
        for a in axioms:
            lines.append(f"    {self._sanitize(a)}[{a}]")
        
        # 预处理高亮定理集合 | Preprocess set of theorems to apply highlight CSS class
        highlight_set = set(highlight_theorems or [])
        all_theorems = self._kg.get_all_theorems()
        
        # 绘制全部定理节点，区分普通/高亮样式 | Render all theorem nodes with normal or highlighted style
        for t in all_theorems:
            node_id = self._sanitize(t)
            if t in highlight_set:
                lines.append(f"    {node_id}[{t}]:::highlighted")
            else:
                lines.append(f"    {node_id}[{t}]")
        
        # 绘制公理直接推导定理的一级有向边 | Draw first-level deduction edges from axioms to direct derived theorems
        for axiom in axioms:
            for theorem in self._kg.get_direct_theorems(axiom):
                lines.append(f"    {self._sanitize(axiom)} --> {self._sanitize(theorem)}")
        
        # 绘制定理间二级、多级推导传递边 | Draw transitive deduction edges between theorem vertices
        for theorem in all_theorems:
            for derived in self._kg.get_direct_theorems(theorem):
                if derived not in axioms:
                    lines.append(f"    {self._sanitize(theorem)} --> {self._sanitize(derived)}")
        
        # 定义高亮节点CSS样式 | Define CSS style class for highlighted theorem nodes
        if highlight_set:
            lines.append("    classDef highlighted fill:#ff9,stroke:#f66,stroke-width:2px")
        
        lines.append("```")
        return "\n".join(lines)
    
    def _sanitize(self, name: str) -> str:
        """清洗节点名称，替换特殊符号为下划线，生成Mermaid合法节点ID | Sanitize vertex name, replace special symbols with underscores to produce valid Mermaid node ID"""
        return (
            name.replace(" ", "_")
            .replace("(", "_")
            .replace(")", "_")
            .replace(".", "_")
            .replace(",", "_")
            .replace(":", "_")
        )