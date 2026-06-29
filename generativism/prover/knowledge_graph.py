# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/prover/knowledge_graph.py
"""
公理-定理知识图谱.
Axiom-Theorem Knowledge Graph.

从生成论论文体系中构建完整的公理-定理推导关系图.
所有推导关系均来自二十七篇论文的严格证明.
Construct complete directed deduction graph of axioms and theorems based on generativism paper system.
All deduction relations originate from rigorous proofs across twenty-seven papers.

公理来源:公理1-5 + 二十七篇论文的全部定理
Axiom Source: Axiom 1–5 + All theorems contained in twenty-seven core papers
"""

from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict


class KnowledgeGraph:
    """
    公理-定理推导关系图.
    Directed deduction graph linking core axioms and derived theorems.
    
    节点:公理(A1-A5)和定理(T1, T2, ...)
    边:推导关系(A -> T 表示定理 T 可从公理 A 推导)
    Nodes: Five fundamental axioms (A1–A5) and all formal theorems
    Edges: Directed deduction relation (A → T means theorem T can be logically derived from axiom A)
    
    所有推导关系基于二十七篇论文的严格证明.
    Every deduction edge is backed by rigorous formal proofs from the full paper corpus.
    """
    
    def __init__(self):
        # 正向邻接表:前驱节点 -> 全部后继推导节点 | Forward adjacency list: source node → list of derived targets
        self._edges: Dict[str, List[str]] = defaultdict(list)
        # 反向邻接表:后继节点 -> 全部前驱支撑节点 | Reverse adjacency list: target node → list of supporting source premises
        self._reverse_edges: Dict[str, List[str]] = defaultdict(list)
        # 图谱全部节点集合 | Complete set of all graph vertices
        self._nodes: Set[str] = set()
        
        # 自动构建完整公理-定理推导图谱 | Auto construct full axiom-theorem deduction graph
        self._build()
    
    def _build(self):
        """从完整论文体系自动加载、构建全部推导关系边 | Load and assemble all deduction edges from paper system"""
        
        # ===== 基础公理节点集合 =====
        # ===== Fundamental axiom vertex set =====
        axioms = ["公理1", "公理2", "公理3", "公理4", "公理5"]
        for a in axioms:
            self._nodes.add(a)
        
        # ===== 公理篇核心定理 =====
        # ===== Core theorems in Axiom Volume =====
        self._add_derivation("公理4", "命题3.1(拓扑闭合等价定理)")
        self._add_derivation("公理4", "定理3.4(全局频率平衡定理)")
        self._add_derivation("公理4", "定理4.2(偶模数生存定理)")
        self._add_derivation("公理1", "推论3.17(离散局部拓扑荷密度)")
        self._add_derivation("公理3", "定理6.2(死寂定理)")
        self._add_derivation("公理5", "定理2.2(拓扑结构的内禀涌现)")
        
        # ===== 动态复分析模块 =====
        # ===== Dynamic Complex Analysis Module =====
        self._add_derivation("公理4", "定理3.1(曲率-挠率耦合)")
        self._add_derivation("公理4", "定理6.6(退化定理的逆命题)")
        self._add_derivation("公理4", "定理6.7(实分析退化定理)")
        
        # ===== 动态拓扑学模块 =====
        # ===== Dynamic Topology Module =====
        self._add_derivation("公理4", "定理3.2(洞定义的等价性)")
        self._add_derivation("公理4", "定理3.3(拓扑荷的全息编码定理)")
        self._add_derivation("公理4", "定理3.5(强耦合拓扑约束必然性)")
        self._add_derivation("公理4", "定理4.1(连通性定义的等价性)")
        
        # ===== 动态群论模块 =====
        # ===== Dynamic Group Theory Module =====
        self._add_derivation("公理4", "定理3.4(群公理的生成论推导)")
        self._add_derivation("公理4", "定理5.1(辛结构的涌现)")
        self._add_derivation("公理4", "定理5.8(诺特定理生成论版本)")
        self._add_derivation("公理4", "定理3.8(伽罗瓦群的生成论解释)")
        
        # ===== 动态逻辑模块 =====
        # ===== Dynamic Logic Module =====
        self._add_derivation("公理4", "定理3.1(真值的拓扑定义)")
        self._add_derivation("公理4", "定理4.1(演绎的动力学定义)")
        self._add_derivation("公理4", "定理4.2(归纳的同步判据)")
        self._add_derivation("公理4", "定理5.1(悖论的正弦函数化解)")
        
        # ===== 动态数论模块 =====
        # ===== Dynamic Number Theory Module =====
        self._add_derivation("公理3", "定理2.3(动态拓扑学素数判定定理)")
        self._add_derivation("公理4", "定理4.1(素数定理的生成论版本)")
        self._add_derivation("公理4", "定理5.2(临界线定位)")
        
        # ===== 算子流分析模块 =====
        # ===== Operator Flow Analysis Module =====
        self._add_derivation("公理4", "定理4.1(辛结构涌现)")
        self._add_derivation("公理4", "定理5.1(自旋-统计对应)")
        self._add_derivation("公理4", "定理7.3(质量作为联合签名)")
        
        # ===== L2层交叉融合理论 =====
        # ===== Layer L2 Cross Fusion Theory =====
        self._add_derivation("公理4", "定理4.1(离散分析-拓扑同一性)")
        self._add_derivation("公理4", "定理3.3(动态拓扑-代数对应原理)")
        self._add_derivation("公理4", "定理5.1(代数-分析对应原理)")
        self._add_derivation("公理4", "定理5.1(双重签名定理)")
        self._add_derivation("公理4", "定理5.1(动力学同构)")
        
        # ===== L3层非阿贝尔涌现理论 =====
        # ===== Layer L3 Non-Abelian Emergence Theory =====
        self._add_derivation("公理1", "引理2.1(可区分性必然性)")
        self._add_derivation("公理4", "定理3.1(非阿贝尔涌现定理)")
        self._add_derivation("公理1", "引理5.1(自指最小性)")
        
        # ===== L4层千禧年难题求解 =====
        # ===== Layer L4 Millennium Problem Resolutions =====
        self._add_derivation("公理4", "定理4.1(自对偶涌现定理)")
        self._add_derivation("公理4", "定理5.1(零点分布的临界线收敛)")
        self._add_derivation("公理4", "定理6.2(BSD猜想)")
        self._add_derivation("公理1", "定理5.1(质量间隙的存在性)")
        self._add_derivation("公理4", "定理5.4(P≠NP)")
        self._add_derivation("公理4", "定理4.1(等周最优的光滑性锁定)")
        self._add_derivation("公理4", "定理7.1(霍奇猜想)")
    
    def _add_derivation(self, source: str, target: str):
        """添加一条单向推导有向边 | Insert one directed deduction edge into graph storage"""
        self._edges[source].append(target)
        self._reverse_edges[target].append(source)
        self._nodes.add(source)
        self._nodes.add(target)
    
    # ========== 对外查询接口 | Public Query API ==========
    
    def get_all_axioms(self) -> List[str]:
        """获取全部五条基础公理 | Return full list of five core foundational axioms"""
        return ["公理1", "公理2", "公理3", "公理4", "公理5"]
    
    def get_all_theorems(self) -> List[str]:
        """获取图谱内全部定理节点 | Return sorted list of all theorem vertices (exclude axioms)"""
        axioms = set(self.get_all_axioms())
        return sorted([n for n in self._nodes if n not in axioms])
    
    def get_direct_theorems(self, axiom: str) -> List[str]:
        """获取由指定公理直接一步推导得到的定理 | Fetch theorems directly derivable in one step from given axiom"""
        return self._edges.get(axiom, [])
    
    def get_all_derivations(self, axiom: str) -> List[str]:
        """获取从指定公理可经任意多步推导得到的全部定理（含间接推导）| Recursively collect all reachable theorems via any-length deduction path"""
        visited = set()
        result = []
        queue = [axiom]
        
        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)
            if current != axiom:
                result.append(current)
            for target in self._edges.get(current, []):
                if target not in visited:
                    queue.append(target)
        
        return result
    
    def trace_backward(self, theorem: str) -> List[List[str]]:
        """
        从目标定理反向溯源，遍历所有从公理抵达该定理的完整推导路径.
        Trace backward from target theorem to enumerate all complete deduction paths originating from axioms.
        
        使用 BFS 找到从公理到定理的所有路径.
        BFS algorithm enumerates every valid axiom-to-theorem logical chain.
        
        参数:
            theorem: 目标定理名称
        返回:
            推导路径列表,每条路径以公理开头、定理结尾
        Args:
            theorem: Name of target theorem vertex to trace back
        Returns:
            List of complete deduction paths; each path starts with an axiom and terminates with target theorem
        """
        axioms = set(self.get_all_axioms())
        all_paths = []
        
        for axiom in axioms:
            paths = self._find_paths(axiom, theorem)
            all_paths.extend(paths)
        
        return all_paths
    
    def _find_paths(self, start: str, end: str) -> List[List[str]]:
        """DFS深度优先搜索，枚举从start节点到end节点的全部简单路径 | DFS to enumerate all simple directed paths between two vertices"""
        result = []
        
        def dfs(current: str, path: List[str], visited: Set[str]):
            if current == end:
                result.append(path.copy())
                return
            for neighbor in self._edges.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    path.append(neighbor)
                    dfs(neighbor, path, visited)
                    path.pop()
                    visited.remove(neighbor)
        
        if start in self._edges:
            dfs(start, [start], {start})
        
        return result
    
    def extract_axiom_support(
        self,
        activated_theorems: List[str],
    ) -> List["AxiomSupport"]:
        """
        给定一组运行中激活的定理，提取支撑该组定理所需的公理集合与推导链路.
        Given a set of activated runtime theorems, extract minimal axiom combinations and supporting deduction chains.
        
        参数:
            activated_theorems: 在演化证明流程中被激活使用的定理名称列表
        返回:
            AxiomSupport 结构化支撑记录列表
        Args:
            activated_theorems: List of theorem names invoked during proof evolution
        Returns:
            List of structured AxiomSupport records documenting axiom dependencies
        """
        # 局部延迟导入，规避循环模块依赖 | Local lazy import to resolve circular module dependency
        from .proof_trace import AxiomSupport
        
        supports = []
        
        for theorem in activated_theorems:
            # 反向溯源至底层公理
            paths = self.trace_backward(theorem)
            
            # 收集支撑该定理的全部唯一公理
            axioms_used = set()
            all_paths = []
            for path in paths:
                for node in path:
                    if node in self.get_all_axioms():
                        axioms_used.add(node)
                all_paths.append(path)
            
            support = AxiomSupport(
                theorem_name=theorem,
                axiom_combination=axioms_used,
                derivation_path=all_paths[0] if all_paths else [],
                confidence=1.0 if axioms_used else 0.0,
                is_direct=len(axioms_used) > 0,
            )
            supports.append(support)
        
        return supports
    
    def check_no_cycles(self) -> bool:
        """
        验证整个推导图谱为有向无环图(DAG).
        Verify the entire deduction graph is a Directed Acyclic Graph (DAG).
        
        公理体系不应存在循环推导，无循环是体系自洽性必要条件.
        Cyclic logical derivation is forbidden; acyclicity is a necessary consistency condition for axiom system.
        """
        visited = set()
        rec_stack = set()
        
        def has_cycle(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            for neighbor in self._edges.get(node, []):
                if neighbor not in visited:
                    if has_cycle(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            rec_stack.remove(node)
            return False
        
        for node in self._nodes:
            if node not in visited:
                if has_cycle(node):
                    return False
        return True
    
    @property
    def num_nodes(self) -> int:
        """图谱总节点数量（公理+全部定理）| Total vertex count (axioms + all theorems)"""
        return len(self._nodes)
    
    @property
    def num_edges(self) -> int:
        """图谱总推导有向边数量 | Total directed deduction edge count"""
        return sum(len(v) for v in self._edges.values())