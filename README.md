```markdown
# Awaken-Φ Core — Generativism Foundational Mathematics Library

**Zero external hyperparameters. Axiom-driven. Topologically traceable.**
**零外部超参。公理驱动。拓扑可追溯。**

[![Python](https://img.shields.io/badge/python-≥3.10-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Architecture](https://img.shields.io/badge/modules-8-orange.svg)](#module-architecture)

---

## Overview / 概述

Awaken-Φ Core (`awaken-phi-core`) is a foundational mathematics library built on the **Generativism** axiom system. It transforms abstract mathematical structures — phase fields, topological charges, isoperimetric optimality, and algebraic signatures — into executable, zero-dependency, **zero-external-hyperparameter** computational engines.
觉醒-Φ 核心库是基于**生成论**公理体系构建的基础数学库。它将抽象的数学结构——相位场、拓扑荷、等周最优、代数签名——转化为可执行的、零外部依赖的、**零外部超参**的计算引擎。

### What Problem Does It Solve? / 解决了什么问题？

Traditional numerical libraries require users to manually tune learning rates, temperatures, coupling strengths, and convergence thresholds. They depend on external linear algebra tools (eigenvalue decomposition, spectral decomposition, continuous integral approximation) that are disconnected from the underlying topological structure of the problem.
传统数值库需要用户手动调节学习率、温度、耦合强度、收敛阈值等超参数。它们依赖外部线性代数工具（特征值分解、谱分解、连续积分逼近），这些工具与问题底层的拓扑结构脱节。

Awaken-Φ Core eliminates all of this. Every computational method is a **direct engineering projection of a specific axiom clause** — no intermediate conversion through external mathematical tools. The engine self-adapts, self-converges, and self-terminates.
觉醒-Φ 核心库消除了这一切。每个计算方法都是**特定公理条款的直接工程投影**——不经过外部数学工具的中间转换。引擎自适应、自收敛、自停机。

### Core Advantages / 核心优势

| Feature / 特性 | Description / 说明 |
|:---|:---|
| **Zero External Hyperparameters / 零外部超参** | No learning rate, temperature, or threshold to tune. The meta-controller computes everything internally from the frustration index and energy landscape. / 无需调节学习率、温度、阈值。元控制器从受挫指数和能量景观中内部计算一切。 |
| **Axiom-Driven / 公理驱动** | Every method traces back to a specific theorem in the Generativism axiom system. Computation is proof. / 每个方法可追溯到生成论公理体系中的特定定理。计算即证明。 |
| **Topologically Traceable / 拓扑可追溯** | The `prover` module reverse-engineers which axiom clauses support any computational result. Full audit trail from axioms to output. / `prover` 模块可反向提取支撑任何计算结果的公理组合。从公理到输出的完整审计链。 |
| **Eight-Module Layered Architecture / 八模块分层架构** | Clean separation of data structures, computational atoms, engine, optimizer, spectral analyzer, composite solver, prover, and auto-router. / 数据结构、计算原子、引擎、优化器、谱分析器、复合求解器、证明器、自动路由器的清晰分层。 |
| **Zero External Dependencies / 零外部依赖** | Only NumPy and SciPy (for basic interpolation). No PyTorch, no TensorFlow, no eigenvalue decomposition. / 仅 NumPy 和 SciPy（基础插值）。无 PyTorch、无 TensorFlow、无特征值分解。 |

---

## Installation / 安装

```bash
pip install awaken-phi-core
```

**Requirements:** Python ≥ 3.10
**系统要求：** Python ≥ 3.10

---

## Repository Mirrors / 仓库镜像

- Main domestic mirror (stable access for China) / 国内主镜像（国内稳定访问）: https://gitee.com/universe-awaken/awaken-phi-core
- Overseas mirror / 海外镜像: https://github.com/universe-awaken/awaken-phi-core
- Two-way automatic synchronization between Gitee and GitHub, all codes, tags and releases stay identical. / Gitee 与 GitHub 双向自动同步，所有代码、标签和发行版保持一致。

---

## Quick Start / 快速开始

Build a ring network, let the engine evolve it to convergence, and inspect the result — all in 10 lines.
构建环形网络，让引擎自动演化至收敛，检查结果——仅需 10 行代码。

```python
from awaken_phi import PixelNetwork, CouplingKernel, Pixel, SolverRouter
import numpy as np

# Build a ring network (N=10, q=256) / 构建环形网络（N=10, q=256）
N, q = 10, 256
pixels = [Pixel(phi=np.random.randint(0, q), tau=0, alpha=10, b=0, g=0, rho=1) for _ in range(N)]
edges = [(i, (i+1)%N, 1.0) for i in range(N)]
network = PixelNetwork(pixels, edges, q)
kernel = CouplingKernel(q)

# Auto-solve / 自动求解
router = SolverRouter()
router.register_network(network, kernel)
result = router.solve()

print(f"Converged: {result.converged}, Steps: {result.steps_taken}")
print(f"Final energy: {result.final_energy:.6f}")
```

Expected output (exact values may vary due to random initialization) / 预期输出（由于随机初始化，具体数值可能略有差异）：

```
Converged: True, Steps: 847
Final energy: 0.000012
```

---

## Module Architecture / 模块架构

The library is organized into eight modules in a strict layered dependency DAG (no circular dependencies).
本库按严格的分层依赖 DAG（无循环依赖）组织为八个模块。

```
Layer 0 (Data / 数据):       generativism.core       — Pixel, Network, Kernel, PhaseField
Layer 1 (Compute / 计算):    generativism.tools       — Pure computational atoms (80+ methods) / 纯计算原子（80+ 方法）
Layer 2 (Engine / 引擎):     generativism.engine      — Self-adaptive state machine / 自适应状态机
Layer 2 (Optimize / 优化):   generativism.hexad       — Hexad system for single-objective optimization / 六元组单目标优化系统
Layer 2 (Spectra / 谱分析):  generativism.zeta        — Zeta operator for algebraic signature extraction / ζ算子代数签名提取
Layer 3 (Composite / 复合):  generativism.composite   — Multi-path nested topology solver / 多路径嵌套拓扑求解器
Layer 4 (Prove / 证明):      generativism.prover      — Reverse axiom-tracing from evolution results / 从演化结果反向公理追踪
Layer 5 (Route / 路由):      generativism.solver      — Auto-router to select the optimal solver module / 自动选择最优求解模块
```

```mermaid
graph TD
    core[core] --> tools
    core --> engine
    core --> hexad
    core --> zeta
    core --> composite
    core --> prover
    core --> solver
    tools --> engine
    tools --> hexad
    tools --> zeta
    tools --> composite
    tools --> prover
    tools --> solver
    engine --> hexad
    engine --> prover
    hexad --> composite
    hexad --> prover
    hexad --> solver
    zeta --> composite
    zeta --> prover
    zeta --> solver
    composite --> prover
    composite --> solver
    prover --> solver
```

---

## Documentation / 文档

| Resource / 资源 | Description / 说明 |
|:---|:---|
| Glossary (Coming Soon) / 术语表（即将推出） | All 200+ concept definitions with axiom sources / 全部 200+ 概念定义及公理来源 |
| Module Specs (Coming Soon) / 模块规范（即将推出） | Full method tables per module / 各模块完整方法表 |
| API Reference (Coming Soon) / API 参考（即将推出） | Detailed function signatures and usage / 详细函数签名与用法 |
| [Examples / 示例](examples/) | Runnable scripts for engine, hexad, zeta, and composite / engine、hexad、zeta、composite 的可运行脚本 |

---

## License / 许可证

This library is distributed under MIT License for academic, research and non-commercial projects.
本库基于 MIT 许可证分发，适用于学术、研究和非商业项目。

All generativism axiom topological algorithms, zero-hyperparameter adaptive evolution framework and reverse axiom tracing mechanism are protected by pending invention patents.
全部生成论公理拓扑算法、零超参自适应演化框架和反向公理溯源机制受发明专利保护。

Any commercial product, industrial service, paid training platform, or commercial derivative development requires formal written patent licensing authorization issued by Chongqing Universe Awaken Technology Co., Ltd.
任何商业产品、工业服务、付费培训平台或商业衍生开发，均需获得重庆宇宙觉醒科技有限公司签发的正式书面专利授权。

Copyright (c) 2026 重庆宇宙觉醒科技有限公司
Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.

See [LICENSE](LICENSE) for full MIT legal text.
详见 [LICENSE](LICENSE) 获取 MIT 完整法律文本。

---

## Citation / 引用

```bibtex
@software{awaken_phi_core_2026,
  author = {Chongqing Universe Awaken Technology Co., Ltd.},
  title = {Awaken-Φ Core: Generativism Foundational Mathematics Library},
  year = {2026},
  url = {https://github.com/universe-awaken/awaken-phi-core}
}
```

---

## References / 参考文献

```bibtex
% === L0 Axiom Series: The Information Pixel Universe ===
% L0 公理系列：信息像素宇宙
@misc{zhao_ipu,
  title = {The Information Pixel Universe: Axiomatic Foundations of Generative Space},
  author = {Zhao, Jun},
  year = {2026},
  publisher = {Zenodo},
  doi = {10.5281/zenodo.20635456},
  url = {https://doi.org/10.5281/zenodo.20635456}
}

% === L0 Pathology of the Continuum and Discrete Substrate ===
% L0 连续统的病态与离散基底
@misc{zhao2026pathologycontinuum,  
  title={The Pathology of the Continuum and the Discrete Substrate: The Inevitable Requirement for Mathematical Self-Consistency},  
  author={Zhao, Jun},  
  year={2026},  
  publisher={Zenodo},  
  doi={10.5281/zenodo.20739887}
}

% === L0 Topology as a Bridge ===
% L0 拓扑作为桥梁
@misc{zhao2026topologybridge,
  title={Topology as a Bridge: The Unification of the Discrete and the Continuous},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20771842}
}

% === L0 The Network ζ-Operator ===
% L0 网络ζ算子
@misc{zhao2026networkzetaoperator,
  title={The Network ζ-Operator: A Complex Analysis Encoder from Number Theory to General Networks},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20807025}
}

% === L1: Dynamic Complex Analysis ===
% L1 动态复分析
@misc{zhao2026dynamic,
  title={Dynamic Complex Analysis: A Self-Sufficient Mathematical System},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20652656}
}

% === L1: Dynamic Topology ===
% L1 动态拓扑学
@misc{zhao2026dynamictopology,
  title={Dynamic Topology: Phase Closure Condition as Topological Invariant and First Principle of Connectivity},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20661554}
}

% === L1: Dynamic Complex Geometry ===
% L1 动态复几何
@misc{zhao2026dynamiccomplexgeometry,
  title={Dynamic Complex Geometry: Unifying Euclidean Space to Calabi-Yau Manifolds from the Phase Coupling Equation},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20674158}
}

% === L1: Operator Flow ===
% L1 算子流
@misc{zhao2026operatorflow,
  title={Operator Flow: The Meta-Law of Physics},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20677055}
}

% === L1: Dynamic Group Theory ===
% L1 动态群论
@misc{zhao2026dynamicgroup,
  title={Dynamic Group Theory: From Phase Closure to Modular Automorphisms},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20685197}
}

% === L1: Dynamic Number Theory ===
% L1 动态数论
@misc{zhao2026dynamicnumbertheory,
  title={Dynamic Number Theory: The Deep Structure of Natural Numbers as Evolution Step Counts},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20686311}
}

% === L1: Dynamic Logic ===
% L1 动态逻辑
@misc{zhao2026dynamiclogic,
  title={Dynamic Logic: Truth as a Topological Convergence State},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20687464}
}

% === L2: Analysis Is Topology ===
% L2 分析即拓扑
@misc{zhao2026analysisistopology,
  title={Analysis Is Topology: The Intrinsic Identity of Gradient Flow and Topological Charge in Dynamic Complex Analysis},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20694976}
}

% === L2: The Dynamic Topology-Algebra Correspondence Principle ===
% L2 动态拓扑-代数对应原理
@misc{zhao2026dynamictopologyalgebra,
  title={The Dynamic Topology-Algebra Correspondence Principle: From Phase Closure to Galois Theory},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20695659}
}

% === L2: The Algebra-Analysis Correspondence Principle ===
% L2 代数-分析对应原理
@misc{zhao2026algebraanalysiscorrespondence,
  title={The Algebra-Analysis Correspondence Principle: The Isomorphism of Group Operations and Gradient Flow},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20698092}
}

% === L2: Physics and Mathematics ===
% L2 物理与数学：双签名
@misc{zhao2026physicsmath,
  title={Physics and Mathematics: Dual Signature and Generative Foundations},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20700658}
}

% === L2: Physics and Logic ===
% L2 物理与逻辑：动力学同构
@misc{zhao2026physicslogic,
  title={Physics and Logic: Generative Foundations of Dynamical Isomorphism},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20709810}
}

% === L2: Time-Varying Holonomy ===
% L2 时变和乐
@misc{zhao2026timevaryingholonomy,
  title={Time-Varying Holonomy: The Dynamical Bridge from Local Phase Coupling to Global Structure},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20823465}
}

% === L3 Non-Abelian Emergence ===
% L3 非阿贝尔涌现
@misc{zhao2026nonabelianemergence,
  title={Non-Abelian Emergence: A Generative Derivation from Axioms to Gauge Field Theory},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20712118}
}

% === L3 Hexad Computation ===
% L3 六元组计算
@misc{zhao2026hexadcomputation,
  title={Hexad Computation: From Non-Abelian Emergence to a General Framework of Computation},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20781861}
}

% === L3 Computation as Proof ===
% L3 计算即证明
@misc{zhao2026computationasproof,  
  title={Computation as Proof: An Epistemological Revolution in Mathematics under the Hexad Framework},  
  author={Zhao, Jun},  
  year={2026},  
  publisher={Zenodo},  
  doi={10.5281/zenodo.20793805}
}

% === L4 The Holomorphic Architecture ===
% L4 全态架构
@misc{zhao2026holomorphicarchitecture,  
  title={The Holomorphic Architecture: Rotation as Computation --- A Generative AI Foundational Framework},  
  author={Zhao, Jun},  
  year={2026},  
  publisher={Zenodo},  
  doi={10.5281/zenodo.20716188}
}

% === L4: O(1) Computation of Topological Charge ===
% L4 拓扑荷的O(1)计算
@misc{zhao2026topologicalcharge,  
  title={O(1) Computation of Topological Charge: Eight Methods and a Unifying Principle},  
  author={Zhao, Jun},  
  year={2026},  
  publisher={Zenodo},  
  doi={10.5281/zenodo.20725002}
}

% === L4 A Generativist Reformulation of the Riemann Hypothesis ===
% L4 黎曼假设的生成论重述
@misc{zhao2026generativistreformulation,
  title={A Generativist Reformulation of the Riemann Hypothesis: Self-Dual Emergence, Periodic Spectral Correspondence, and the Inevitability of the Critical Line 1/2},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20741956}
}

% === L4 A Generativist Proof of the BSD Conjecture ===
% L4 BSD猜想生成论证明
@misc{zhao2026generativistproof,  
  title={A Generativist Proof of the BSD Conjecture: Self-Dual Emergence of Elliptic Curve Spiral Tori},  
  author={Zhao, Jun},  
  year={2026},  
  publisher={Zenodo},  
  doi={10.5281/zenodo.20744378}
}

% === L4 The Yang-Mills Existence and Mass Gap ===
% L4 杨-米尔斯存在性与质量间隙
@misc{zhao2026yangmills,  
  title={The Yang-Mills Existence and Mass Gap: Non-Abelian Emergence and the Energy-Spectrum Signature of Topological Charge Locking},  
  author={Zhao, Jun},  
  year={2026},  
  publisher={Zenodo},  
  doi={10.5281/zenodo.20755554}
}

% === L4 P vs NP ===
% L4 P vs NP问题
@misc{zhao2026pvsnp,
  title={P vs NP: Topological Classification of Energy Landscapes and the Generative Foundation of Computational Complexity},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20759938}
}   

% === L4 Existence and Smoothness of the Navier-Stokes Equations ===
% L4 纳维-斯托克斯方程的存在性与光滑性
@misc{zhao2026navierstokes,
  title={Existence and Smoothness of the Navier-Stokes Equations: The Boundary of Emergent Continuity Locked by Isoperimetric Optimality},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20770922}
}

% === L4 The Hodge Conjecture ===
% L4 霍奇猜想
@misc{zhao2026hodgeconjecture,
  title={The Hodge Conjecture: The Inevitable Signature of the Three-Discipline Unification Loop in Complex Algebraic Geometry},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20780057}
}

% === L4 Topological Information Theory ===
% L4 拓扑信息论
@misc{zhao2026topologicalinformationtheory,
  title={Topological Information Theory: An Information-Theoretic Foundation for Hexad Computation},
  author={Zhao, Jun},
  year={2026},
  publisher={Zenodo},
  doi={10.5281/zenodo.20809509}
}
```