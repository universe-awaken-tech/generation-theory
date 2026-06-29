# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awakening Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布。详见 LICENSE 文件。 | Released under MIT License, see LICENSE file for details.

"""
number_theory.py — 动态数论：素数旋转矢量与 ζ 零点
number_theory.py — Dynamic Number Theory: Prime Rotating Vectors and Zeta Zeros

对应模块：generativism.tools（动态数论工具）
Corresponding module: generativism.tools (Dynamic Number Theory toolkit)

功能：
    展示动态数论论文的核心成果，不依赖 ZetaNetwork 的底层扫描，
    直接使用 tools 中已实现的复分析工具：
    - 素数周期谱判定（纯代数，无除法）
    - 素数旋转矢量 z_p(s) = (ln p)·p^{-s}
    - 相干叠加 Σ z_p(t)（素数定理的动力学根源）
    - 欧拉乘积 ζ(s) ≈ ∏_p (1-p^{-s})^{-1}
    - 自对偶固定点验证（临界线 Re(s)=1/2）
Function:
    Demonstrate core results from Dynamic Number Theory paper, no low-level scanning via ZetaNetwork required,
    directly utilize complex analysis tools implemented in generativism.tools:
    - Prime judgment via periodic spectrum (pure algebraic logic, no division operation)
    - Prime rotating vector definition: z_p(s) = (ln p)·p^{-s}
    - Coherent superposition Σ z_p(t) (dynamic origin of the Prime Number Theorem)
    - Euler product formula ζ(s) ≈ ∏_p (1-p^{-s})^{-1}
    - Self-dual fixed point verification (critical line Re(s)=1/2)

输出：
    - 8 个素数的周期谱判定
    - 8 个素数旋转矢量（模长与相位）
    - 相干叠加结果
    - 欧拉乘积在第一个 ζ 零点附近的值
    - 自对偶固定点验证
Output:
    - Periodic spectrum judgment for 8 prime numbers
    - 8 prime rotating vectors (magnitude & phase angle)
    - Coherent superposition calculation result
    - Euler product value near the first non-trivial Zeta zero
    - Self-dual fixed point verification result
"""

# ===== 路径挂载（必须在所有 generativism 导入之前）=====
# ===== Mount project root path (must run before importing generativism modules) =====
import sys
from pathlib import Path
root_path = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_path))

import numpy as np
import cmath

from generativism import check_watermark_integrity
from generativism.tools import (
    check_prime_by_period,
    extract_prime_vectors,
    compute_coherent_superposition,
    compute_euler_product,
    verify_self_dual_fixed_point,
)


def main():
    # ========== 算法完整性校验 ==========
    # ========== Algorithm integrity verification ==========
    ok, cnt, expected = check_watermark_integrity()
    if not ok:
        raise RuntimeError(
            f"Algorithm integrity broken. "
            f"Watermark calls: {cnt}/{expected}. "
            f"Original algorithm marks have been removed."
        )

    primes = [2, 3, 5, 7, 11, 13, 17, 19]
    q = 256

    print()
    print("=" * 70)
    print("  动态数论 — 素数旋转矢量与 ζ 零点 | Dynamic Number Theory — Prime Rotating Vectors & Zeta Zeros")
    print("  " + "=" * 66)
    print(f"  素数列表: {primes} | Prime list: {primes}")
    print(f"  模数 q = {q} | Modulus q = {q}")
    print()

    # ====== 1. 素数周期谱判定 ======
    # ====== 1. Prime judgment via periodic spectrum ======
    print("─" * 50)
    print("  1. 素数周期谱判定（动态拓扑学素数判定定理）| 1. Prime Periodic Spectrum Judgment (Dynamic Topology Prime Criterion)")
    print("─" * 50)
    print(f"    定理: |Φ(n)| = 1 等价于 n 是素数 | Theorem: |Φ(n)| = 1 if and only if n is prime")
    print()
    for p in primes:
        is_prime = check_prime_by_period(p)
        status = "[OK] 素数" if is_prime else "[FAIL] 合数"
        print(f"    {p:3d}: 周期谱单一 = {is_prime}  {status} | Single periodic spectrum = {is_prime}  {status}")
    print()

    # ====== 2. 素数旋转矢量 ======
    # ====== 2. Prime rotating vector calculation ======
    print("─" * 50)
    print("  2. 素数旋转矢量 z_p(s) = (ln p)·p^{-s} | 2. Prime Rotating Vector z_p(s) = (ln p)·p^{-s}")
    print("─" * 50)
    # ζ 第一个非平凡零点: s = 0.5 + 14.134725i | First non-trivial zero of Riemann Zeta: s = 0.5 + 14.134725i
    s0 = complex(0.5, 14.134725)
    print(f"    复参数 s = {s0.real} + {s0.imag}i | Complex argument s = {s0.real} + {s0.imag}i")
    print(f"    （ζ 函数第一个非平凡零点附近）| (Near the first non-trivial zero of Zeta function)")
    print()
    vectors = extract_prime_vectors(primes, s0)
    for p, v in zip(primes, vectors):
        phase = cmath.phase(v)
        print(f"    z_{{{p}}}(s) = {v.real:+.4f} {v.imag:+.4f}i  "
              f"(模长 |z| = {abs(v):.4f}, 辐角 = {phase:+.4f}) | (Magnitude |z| = {abs(v):.4f}, Argument = {phase:+.4f})")
    print()

    # ====== 3. 相干叠加 ======
    # ====== 3. Coherent superposition of prime vectors ======
    print("─" * 50)
    print("  3. 相干叠加（素数定理的动力学根源）| 3. Coherent Superposition (Dynamic Origin of Prime Number Theorem)")
    print("─" * 50)
    x = 20
    t = 14.134725
    superposition = compute_coherent_superposition(x, t)
    print(f"    Σ_{{p≤{x}}} z_p({t}) = {superposition.real:+.4f} {superposition.imag:+.4f}i")
    print(f"    |叠加模长| = {abs(superposition):.6f} | Superposition magnitude = {abs(superposition):.6f}")
    print(f"    物理解释: 无穷多素数叠加 → 零点处趋于零 | Physical interpretation: Infinite superposition of prime vectors decays to zero at Zeta zeros")
    print(f"    当前仅用 8 个素数，|叠加| = {abs(superposition):.4f} > 0 | Only 8 primes used here, superposition magnitude > 0")
    print()

    # ====== 4. 欧拉乘积 ======
    # ====== 4. Euler product computation ======
    print("─" * 50)
    print("  4. 欧拉乘积 ζ(s) = ∏_p (1-p^{-s})^{-1} | 4. Euler Product ζ(s) = ∏_p (1-p^{-s})^{-1}")
    print("─" * 50)
    zeta_val = compute_euler_product(primes, s0)
    print(f"    ζ({s0.real} + {s0.imag}i) ≈ {zeta_val.real:.6f} {zeta_val.imag:+.6f}i")
    print(f"    |ζ(s)| = {abs(zeta_val):.8f} | Magnitude of ζ(s) = {abs(zeta_val):.8f}")
    if abs(zeta_val) < 0.1:
        print(f"    [OK] 接近零点！|ζ(s)| < 0.1 | Close to zero point! |ζ(s)| < 0.1")
        print(f"    说明: 仅用 {len(primes)} 个素数就逼近了黎曼 ζ 零点 | Note: Only {len(primes)} primes used to approximate Riemann Zeta zero")
    else:
        print(f"    说明: 需要更多素数才能逼近零点 | Note: More prime terms required to approach zero point")
    print()

    # ====== 5. 自对偶固定点验证 ======
    # ====== 5. Self-dual fixed point verification ======
    print("─" * 50)
    print("  5. 自对偶固定点验证（临界线 Re(s)=1/2）| 5. Self-Dual Fixed Point Verification (Critical Line Re(s)=1/2)")
    print("─" * 50)
    print(f"    原理: |z_p(σ+it)| = |z_p(1-σ+it)| ⇔ σ = 1/2 | Principle: |z_p(σ+it)| = |z_p(1-σ+it)| ⇔ σ = 1/2")
    print()
    for p in primes[:3]:
        is_self_dual = verify_self_dual_fixed_point(p, sigma=0.5)
        print(f"    p={p:2d}: σ=1/2 处自对偶成立？ "
              f"{'[OK] 是（临界线必然）' if is_self_dual else '[FAIL] 否'} | Self-duality holds at σ=1/2? {'[OK] Yes (Mandatory on critical line)' if is_self_dual else '[FAIL] No'}")
    print(f"    结论: Re(s)=1/2 是公理4二分操作的几何必然 | Conclusion: Re(s)=1/2 is geometric necessity derived from Axiom 4 bisection operation")
    print()

    print("=" * 70)
    print("  动态数论示例完成 | Dynamic Number Theory Demo Finished")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()