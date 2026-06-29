# Copyright (c) 2026 重庆宇宙觉醒科技有限公司
# Copyright (c) 2026 Chongqing Universe Awaken Technology Co., Ltd.
# Released under MIT License, see LICENSE for full terms.
# 基于 MIT 许可证发布.详见 LICENSE 文件. | Released under MIT License, see LICENSE file for details.

# generativism/tools/complex_ops.py
"""复数域运算工具集 — 耦合复数表示、交换相位、素数旋转矢量、ζ算子相关复分析计算
Complex domain operation toolkit — Complex coupling representation, exchange phase, prime rotation vectors, ζ-operator complex analysis routines
"""

from typing import List
import numpy as np
import cmath


def represent_coupling_complex(K_delta: int, q: int) -> complex:
    """
    复数耦合核构造 K̃(Δ) = K(Δ)·ω^Δ, 其中单位根 ω = e^{2πi/q}.
    Construct complex-valued coupling kernel K̃(Δ) = K(Δ)·ω^Δ, primitive root of unity ω = e^{2πi/q}.
    
    公理来源:ζ算子 命题2.2(复数表示的唯一性)
    算法复杂度:O(1)
    Axiom Source: ζ Operator Proposition 2.2 (Uniqueness of complex representation)
    Computational Complexity: O(1)
    """
    omega = cmath.exp(2j * np.pi / q)
    exponent = K_delta if K_delta >= 0 else K_delta + q
    return K_delta * (omega ** exponent)


def compute_exchange_phase(I: float) -> complex:
    """
    粒子交换相位因子 e^{2πi·I}.
    I ∈ 整数 → 相位1(玻色统计), I ∈ 半整数 → 相位-1(费米统计).
    Particle exchange phase factor e^{2πi·I}.
    I ∈ Integer → phase = 1 (bosonic statistics), I ∈ Half-integer → phase = -1 (fermionic statistics).
    
    公理来源:算子流 定理5.2
    算法复杂度:O(1)
    Axiom Source: Operator Flow Theorem 5.2
    Computational Complexity: O(1)
    """
    return cmath.exp(2j * np.pi * I)


def classify_statistics_from_charge(I: float) -> str:
    """
    根据拓扑荷I判定粒子统计类型：整数I=玻色，半整数I=费米，其余分数=任意子.
    Classify particle statistical type from topological charge I: integer I = bosonic, half-integer I = fermionic, other fractional = anyonic.
    
    公理来源:算子流 Sec.5.3(自旋-统计对应定理)
    算法复杂度:O(1)
    Axiom Source: Operator Flow Section 5.3 (Spin-Statistics Correspondence Theorem)
    Computational Complexity: O(1)
    """
    rounded = round(I)
    if abs(I - rounded) < 1e-9:
        return "bosonic"  # 整数拓扑荷 → 玻色子 | Integer topological charge → boson
    
    half_int = round(2 * I) / 2
    if abs(I - half_int) < 1e-9 and abs(half_int - round(half_int)) > 1e-9:
        return "fermionic"  # 半整数拓扑荷 → 费米子 | Half-integer topological charge → fermion
    
    return "anyonic"  # 其他分数拓扑荷 → 任意子 | Other fractional charge → anyon


def compute_euler_product(primes: List[int], s: complex) -> complex:
    """
    黎曼ζ函数欧拉乘积形式 ζ(s) = ∏_p (1-p^{-s})^{-1}.
    Euler product form of Riemann ζ function ζ(s) = ∏_p (1-p^{-s})^{-1}.
    
    公理来源:动态数论 Sec.3.2
    算法复杂度:O(|primes|)
    Axiom Source: Dynamic Number Theory Section 3.2
    Computational Complexity: O(number of primes)
    """
    result = complex(1.0, 0.0)
    for p in primes:
        result /= (1.0 - p ** (-s))
    return result


def extract_prime_vectors(primes: List[int], s: complex) -> List[complex]:
    """
    提取素数旋转复矢量 z_p = Λ(p)·p^{-s}.
    Λ(p) = ln(p) 为冯·曼戈尔特(Von Mangoldt)函数取值.
    Extract prime rotation complex vectors z_p = Λ(p)·p^{-s}.
    Λ(p) = ln(p) denotes Von Mangoldt function value.
    
    公理来源:动态数论 Sec.3.3-3.4
    算法复杂度:O(|primes|)
    Axiom Source: Dynamic Number Theory Section 3.3–3.4
    Computational Complexity: O(number of primes)
    """
    vectors = []
    for p in primes:
        modulus = np.log(p) if p > 1 else 0.0
        vectors.append(modulus * (p ** (-s)))
    return vectors


def compute_coherent_superposition(x: float, t: float) -> complex:
    """
    素数旋转矢量相干叠加 Σ_{p≤x} (ln p)·e^{-it ln p}，对应ζ函数临界线振荡项.
    Coherent superposition of prime rotation vectors Σ_{p≤x} (ln p)·e^{-it ln p}, corresponds to critical line oscillatory term of ζ function.
    
    公理来源:动态数论 Sec.4.1
    算法复杂度:O(π(x))，π(x)为x以内素数个数
    Axiom Source: Dynamic Number Theory Section 4.1
    Computational Complexity: O(π(x)), π(x) = prime-counting function
    """
    # 埃氏筛生成不大于x的全部素数 | Sieve of Eratosthenes generate all primes ≤ x
    primes = _sieve_primes(int(x))
    total = complex(0.0, 0.0)
    for p in primes:
        total += np.log(p) * cmath.exp(-1j * t * np.log(p))
    return total


def verify_self_dual_fixed_point(p: int, sigma: float) -> bool:
    """
    ζ自对偶不动点校验：|z_p(s)| = |z_p(1-s)| 等价于 Re(s)=σ=1/2.
    Self-dual fixed point verification for ζ: |z_p(s)| = |z_p(1-s)| holds iff real part σ = 1/2.
    
    数学条件:p^{-σ} = p^{-(1-σ)} ⇒ σ = 1/2
    Mathematical condition: p^{-σ} = p^{-(1-σ)} ⇒ σ = 1/2
    
    公理来源:动态数论 定理5.2
    算法复杂度:O(1)
    Axiom Source: Dynamic Number Theory Theorem 5.2
    Computational Complexity: O(1)
    """
    return abs(sigma - 0.5) < 1e-9


def compute_optimal_symmetry_center(q: int) -> float:
    """
    ζ最优对称中心 Re(s) = 1/2；偶模数系统满足对偶稳定，奇模数无合法对称中心.
    Optimal symmetry center Re(s) = 1/2: even-modulus systems satisfy dual stability, odd modulus has valid symmetry center none.
    
    公理来源:物理-数学双签名 Sec.7.2
    算法复杂度:O(1)
    Axiom Source: Dual Physical-Mathematical Signature Section 7.2
    Computational Complexity: O(1)
    """
    if q % 2 != 0:
        return 0.0  # 奇模数无合法自对偶对称中心 | Odd modulus has no valid self-dual symmetry center
    return 0.5


def _sieve_primes(n: int) -> List[int]:
    """埃拉托斯特尼筛法生成 [2,n] 区间全部素数 | Sieve of Eratosthenes generate all primes within interval [2,n]"""
    if n < 2:
        return []
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = False
    return [i for i, is_prime in enumerate(sieve) if is_prime]