# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

"""
基础环形像素网络拓扑演化完整示例
Basic Ring Pixel Network Topology Evolution Full Demo
"""
import sys
from pathlib import Path
# 自动把上级根目录加入Python搜索路径，解决generativism模块找不到
root_path = Path(__file__).parent.parent
sys.path.insert(0, str(root_path))

import numpy as np
# 顶层统一导出API
from generativism import (
    PixelNetwork,
    Pixel,
    CouplingKernel,
    SolverRouter,
    compute_local_topological_charge,
    compute_path_winding_number,
    detect_holes_dynamic,
    check_simple_connectivity
)

# 全局参数配置 Global parameter config
MOD_Q = 256
PIXEL_COUNT = 16
MAX_ITER = 5000

def main():
    # 1. 构造环形像素 Construct ring pixel array
    pixel_list = []
    for idx in range(PIXEL_COUNT):
        rand_phi = np.random.randint(0, MOD_Q)
        pixel_list.append(Pixel(
            phi=rand_phi,
            tau=0,
            alpha=10,
            b=0,
            g=0,
            rho=1
        ))
    # 环形耦合边 Ring coupling edges
    edge_list = []
    for i in range(PIXEL_COUNT):
        j = (i + 1) % PIXEL_COUNT
        edge_list.append((i, j, 1.0))
    # 初始化网络与耦合核 Init network & coupling kernel
    net = PixelNetwork(pixel_list, edge_list, MOD_Q)
    kernel = CouplingKernel(MOD_Q)
    # 求解路由绑定 Bind solver router
    router = SolverRouter()
    router.register_network(net, kernel)
    # 执行演化求解 Run evolution solve
    result = router.solve(max_iter=MAX_ITER)

    # 演化结果输出 Print evolution result
    print("=" * 60)
    print("基础环形拓扑演化结果 | Basic Ring Topology Evolution Result")
    print("=" * 60)
    print(f"全局收敛状态 Global Converged: {result.converged}")
    print(f"总迭代步数 Total Steps: {result.steps_taken}")
    print(f"稳态最终能量 Final Equilibrium Energy: {result.final_energy:.6f}")
    hole_list = detect_holes_dynamic(net, [p.phi for p in pixel_list], MOD_Q)
    print(f"拓扑缺陷数量 Topological Hole Count: {len(hole_list)}")
    print(f"单连通判定 Simply Connected: {check_simple_connectivity(net, [p.phi for p in pixel_list], MOD_Q)}")
    print("=" * 60)

if __name__ == "__main__":
    main()