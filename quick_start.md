# Awaken-Φ Core Quick Start Guide
# Awaken-Φ Core 快速上手指南

## 1. Environment Requirements
## 1. 环境要求
- Python >= 3.10
- Dependencies: numpy, scipy
- Python >= 3.10
- 依赖库：numpy、scipy

## 2. Two Usage Modes
## 2. 两种使用方式
### Mode 1: Install via pip (after official release)
### 方式一：pip 安装（正式发布后可用）
```bash
pip install awaken-phi-core
```

### Mode 2: Run local source code (for development & testing)
### 方式二：本地源码运行（开发/测试场景）
1. Clone repository
1. 克隆仓库
Domestic mirror (Gitee)
国内镜像（Gitee）
```bash
git clone https://gitee.com/universe-awaken/awaken-phi-core.git
cd awaken-phi-core
```
Overseas mirror (GitHub)
海外镜像（GitHub）
```bash
git clone https://github.com/universe-awaken/awaken-phi-core.git
cd awaken-phi-core
```

2. Install dependencies
2. 安装依赖
```bash
pip install numpy scipy
```

## 3. One-Click Full Project Pre-Release Inspection (Release Acceptance Script)
## 3. 一键全项目预检（发布验收脚本）
Run full automated test suite, execute all demo examples in batch, output standardized acceptance report
执行完整自动化检测，批量运行全部示例，输出标准化验收报告
```cmd
python pre_release_check.py
```
Output mark `✅ ALL PRE-RELEASE CHECKS PASSED` means all source code runs without errors and is ready for use.
输出标识 `✅ ALL PRE-RELEASE CHECKS PASSED` 代表全部代码无报错，可正常使用。

## 4. Run Independent Demos Separately
## 4. 独立运行示例
The `examples/` folder contains 4 complete runnable demo scripts
项目 `examples/` 内置4套完整可运行演示脚本
```cmd
# Basic ring topology evolution demo
# 基础环形拓扑演化示例
python examples/basic_evolution.py

# Multi-layer nested composite topology solver demo
# 多层嵌套复合拓扑求解示例
python examples/composite_topology.py

# Hexad six-tuple graph coloring optimization demo
# Hexad六元组图着色优化示例
python examples/graph_coloring.py

# Zeta operator dynamic number theory prime & zero point analysis demo
# Zeta算子动态数论素数与零点分析示例
python examples/number_theory.py
```

## 5. Minimal Minimal Demo (10 lines, copy & run directly)
## 5. 极简最小Demo（10行可直接复制运行）
```python
from awaken_phi import PixelNetwork, CouplingKernel, Pixel, SolverRouter
import numpy as np

N, q = 10, 256
pixels = [Pixel(phi=np.random.randint(0, q), tau=0, alpha=10, b=0, g=0, rho=1) for _ in range(N)]
edges = [(i, (i+1)%N, 1.0) for i in range(N)]
network = PixelNetwork(pixels, edges, q)
kernel = CouplingKernel(q)

router = SolverRouter()
router.register_network(network, kernel)
result = router.solve()

print(f"Converged: {result.converged}, Steps: {result.steps_taken}")
print(f"Final energy: {result.final_energy:.6f}")
```

## 6. Frequently Asked Questions
## 6. 常见问题
### Q1: UnicodeEncodeError when running on Windows
### Q1：Windows运行出现 UnicodeEncodeError
A: `pre_release_check.py` has built-in UTF-8 compatibility for batch execution; if error occurs in single script run, execute environment variable command first:
A：使用 `pre_release_check.py` 批量执行时脚本已自动兼容UTF8；单独运行若报错，执行前置环境变量命令：
```cmd
set PYTHONIOENCODING=utf-8
python xxx.py
```

### Q2: Import missing error during execution
### Q2：运行时报导入缺失
A: Ensure the current terminal working directory is the project root folder; do NOT run scripts directly inside the examples folder.
A：确保当前终端工作目录为项目根目录，不要在examples文件夹内直接运行脚本。

### Q3: Commercial usage authorization
### Q3：商用使用授权
A: The code is open-sourced under MIT license, free for academic and non-commercial use. All underlying generativism topological algorithms are protected by invention patents. Written patent authorization from Chongqing Universe Awaken Technology Co., Ltd. is required for commercial products and paid services.
A：代码遵循MIT开源协议，学术、非商用场景免费使用；全部底层生成论拓扑算法受发明专利保护，商业产品、付费服务需向重庆宇宙觉醒科技有限公司申请书面专利授权。

## 7. Supporting Documents
## 7. 配套文档
- README.md: Full architecture, module introduction, academic references
- README.md：完整架构、模块介绍、学术参考文献
- LICENSE: Bilingual MIT open-source license agreement
- LICENSE：双语MIT开源许可协议
- examples/: Full set of runnable demo projects
- examples/：全套可运行演示工程
- pre_release_check.py: Automated release acceptance tool
- pre_release_check.py：自动化发布验收工具