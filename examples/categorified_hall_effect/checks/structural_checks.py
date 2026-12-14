#!/usr/bin/env python3
"""Quantitative Matrix & Mathematical Invariant Verification Suite (Tests 1-4).

Model and second-quantization conventions:
  - Qi-Wu-Zhang (QWZ) two-band model:
      d(k) = (sin k_x, sin k_y, -1 + cos k_x + cos k_y),
      P(k) = (I - n(k) . sigma) / 2  (lower-band Chern number C_- = +1),
      h_Delta(k) = Delta (I - 2 P(k)) = Delta (n(k) . sigma).
  - Quadratic-Dirac C = +2 two-band model:
      d^(2)(k) = (sin^2 k_x - sin^2 k_y, 2 sin k_x sin k_y, -1 + cos k_x + cos k_y).
  - Second quantization dGamma(m) = 0 (+) m (+) tr(m) on 4-state Fock space
    C (+) C^2 (+) C, and multi-layer 16-state (4^2) / 64-state (4^3) tensor stacks.

Run with Python 3 + NumPy:
  python3 examples/categorified_hall_effect/checks/structural_checks.py
"""
from __future__ import annotations

import csv
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np


SIGMA = np.array(
    [[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]],
    dtype=complex,
)
I2 = np.eye(2, dtype=complex)
I4 = np.eye(4, dtype=complex)

# 8th-order central finite-difference weights for first derivative:
# f'(x) ~= sum_m c_m [f(x + m h) - f(x - m h)] / h, truncation error O(h^8).
FD8_OFFSETS = (1, 2, 3, 4)
FD8_WEIGHTS = (4.0 / 5.0, -1.0 / 5.0, 4.0 / 105.0, -1.0 / 280.0)


def dagger(m: np.ndarray) -> np.ndarray:
    """Hermitian conjugate on the last two matrix axes."""
    return m.conj().swapaxes(-1, -2)


def dgamma(m: np.ndarray) -> np.ndarray:
    """dGamma(m) = 0 (+) m (+) tr(m) in vacuum, 1-particle, and 2-particle blocks."""
    out = np.zeros((*m.shape[:-2], 4, 4), dtype=complex)
    out[..., 1:3, 1:3] = m
    out[..., 3, 3] = np.trace(m, axis1=-2, axis2=-1)
    return out


N4_OP = dgamma(I2)  # diag(0, 1, 1, 2)


def geometry_qwz(kx: np.ndarray, ky: np.ndarray) -> tuple[tuple[np.ndarray, np.ndarray, np.ndarray], np.ndarray, np.ndarray, np.ndarray]:
    """QWZ C = +1 unit Hamiltonian n.sigma, velocities (dn/dk_i).sigma, Berry curvature f, unit vector n, norm r."""
    kx, ky = np.broadcast_arrays(kx, ky)
    sx, sy, cx, cy = np.sin(kx), np.sin(ky), np.cos(kx), np.cos(ky)
    z = np.zeros_like(kx, dtype=float)
    vec = lambda x, y, w: np.stack((x, y, w), axis=-1)
    d = vec(sx, sy, -1.0 + cx + cy)
    r = np.linalg.norm(d, axis=-1, keepdims=True)
    n = d / r
    dn = lambda dd: (dd - n * (n * dd).sum(axis=-1, keepdims=True)) / r
    nx, ny = dn(vec(cx, z, -sx)), dn(vec(z, cy, -sy))
    mats = tuple(np.einsum("...j,jab->...ab", u, SIGMA) for u in (n, nx, ny))
    f = 0.5 * (n * np.cross(nx, ny)).sum(axis=-1)
    return mats, f, n, r[..., 0]


def geometry_c2(kx: np.ndarray, ky: np.ndarray) -> tuple[tuple[np.ndarray, np.ndarray, np.ndarray], np.ndarray]:
    """Smooth two-band C = +2 model d = (sin^2 kx - sin^2 ky, 2 sin kx sin ky, -1 + cos kx + cos ky)."""
    kx, ky = np.broadcast_arrays(kx, ky)
    sx, sy, cx, cy = np.sin(kx), np.sin(ky), np.cos(kx), np.cos(ky)
    vec = lambda x, y, w: np.stack((x, y, w), axis=-1)
    d = vec(sx**2 - sy**2, 2.0 * sx * sy, -1.0 + cx + cy)
    r = np.linalg.norm(d, axis=-1, keepdims=True)
    n = d / r
    dn = lambda dd: (dd - n * (n * dd).sum(axis=-1, keepdims=True)) / r
    nx = dn(vec(2.0 * sx * cx, 2.0 * cx * sy, -sx))
    ny = dn(vec(-2.0 * sy * cy, 2.0 * sx * cy, -sy))
    mats = tuple(np.einsum("...j,jab->...ab", u, SIGMA) for u in (n, nx, ny))
    f = 0.5 * (n * np.cross(nx, ny)).sum(axis=-1)
    return mats, f


def trace_hall(
    k_grand: np.ndarray,
    jx: np.ndarray,
    jy: np.ndarray,
    beta: float = 1.0,
    eta: float = 0.0,
) -> np.ndarray:
    """Gibbs-weighted antisymmetric Lehmann Hall integrand (dc at eta=0, Stieltjes-regulated at eta>0)."""
    e, u = np.linalg.eigh(k_grand)
    jx_eig, jy_eig = (dagger(u) @ j @ u for j in (jx, jy))
    p = np.exp(-beta * (e - e[..., :1]))
    p /= p.sum(axis=-1, keepdims=True)
    gap = e[..., None, :] - e[..., :, None]  # E_b - E_a
    dp = p[..., :, None] - p[..., None, :]
    tol = 128.0 * np.finfo(float).eps * np.maximum(1.0, np.abs(e).max(axis=-1))[..., None, None]
    deg = np.abs(gap) <= tol
    assert np.max(np.abs(dp[deg])) < 1e-12, f"Degeneracy Gibbs mismatch: {np.max(np.abs(dp[deg]))}"
    denom = gap**2 + eta**2
    w = np.divide(dp, denom, out=np.zeros_like(gap), where=gap > tol)
    return -2.0 * (w * (jx_eig * jy_eig.swapaxes(-1, -2)).imag).sum(axis=(-2, -1))


def stack_ops(layers: list[tuple[np.ndarray, np.ndarray, np.ndarray]]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Sum single-layer operators across an M-layer tensor-product Fock space (dim 4^M)."""
    m_count = len(layers)
    batch_shape = layers[0][0].shape[:-2]
    dim = 4**m_count
    totals = [np.zeros((*batch_shape, dim, dim), dtype=complex) for _ in range(3)]
    for idx, ops in enumerate(layers):
        left_dim = 4**idx
        right_dim = 4 ** (m_count - 1 - idx)
        eye_left = np.eye(left_dim, dtype=complex)
        eye_right = np.eye(right_dim, dtype=complex)
        for comp in range(3):
            op = ops[comp]
            if left_dim > 1:
                op = np.einsum("ij,...kl->...ikjl", eye_left, op).reshape(*batch_shape, left_dim * 4, left_dim * 4)
            if right_dim > 1:
                cur_d = op.shape[-1]
                op = np.einsum("...ij,kl->...ikjl", op, eye_right).reshape(*batch_shape, cur_d * right_dim, cur_d * right_dim)
            totals[comp] += op
    return totals[0], totals[1], totals[2]


def expm_hermitian_factor(gen: np.ndarray, angle: float) -> np.ndarray:
    """Exact unitary exp(-i * angle * gen) for Hermitian generator gen via eigendecomposition."""
    evals, evecs = np.linalg.eigh(gen)
    phases = np.exp(-1j * angle * evals)
    return (evecs * phases[..., None, :]) @ dagger(evecs)


def periodic_su2_fock_rebase(kx: np.ndarray, ky: np.ndarray) -> np.ndarray:
    """Periodic k-dependent Fock rebase W_0(k) = Gamma(U(k)) on 4-state Fock space (from hall_fock.py)."""
    kx, ky = np.broadcast_arrays(kx, ky)
    ang = 0.41 + 0.13 * np.sin(kx + ky)
    phase = np.exp(1j * ky)
    c, s = np.cos(ang), np.sin(ang)
    w = np.zeros((*kx.shape, 4, 4), dtype=complex)
    w[..., 0, 0] = 1.0
    w[..., 3, 3] = 1.0
    w[..., 1, 1] = c
    w[..., 2, 2] = c
    w[..., 2, 1] = phase * s
    w[..., 1, 2] = -phase.conj() * s
    return w


# ============================================================================
# TEST 1: Ehresmann Probe Connection 2-Jet Invariance vs Naive Derivative Error
# ============================================================================
def run_test1(n_mesh: int, rows: list[dict[str, Any]]) -> dict[str, Any]:
    grid = -np.pi + (2.0 * np.pi / n_mesh) * np.arange(n_mesh)
    kx, ky = np.meshgrid(grid, grid, indexing="ij")
    beta = 1.0
    delta = math.log(2.0)
    alpha = 0.8
    bz_weight = 2.0 * np.pi / (n_mesh**2)

    (nmat, nxmat, nymat), f_berry, nvec, _ = geometry_qwz(kx, ky)
    nz_integral = float(bz_weight * nvec[..., 2].sum())

    # Twist unitary W(theta) = exp(-i alpha sin(theta_x) Sigma_x / 2) exp(-i alpha sin(theta_y) Sigma_y / 2)
    def w_twist(tx: float, ty: float, sigma_x: np.ndarray, sigma_y: np.ndarray) -> np.ndarray:
        ux = expm_hermitian_factor(sigma_x, 0.5 * alpha * math.sin(tx))
        uy = expm_hermitian_factor(sigma_y, 0.5 * alpha * math.sin(ty))
        return ux @ uy

    # 1A: 4-state Grand-Fock model at beta=1, Delta=ln 2, mu=0 (true response = 1/3)
    sig_x4, sig_y4 = dgamma(SIGMA[0]), dgamma(SIGMA[1])
    h4 = dgamma(delta * nmat)
    jx4 = dgamma(delta * nxmat)
    jy4 = dgamma(delta * nymat)

    val4_true = float(bz_weight * trace_hall(h4, jx4, jy4, beta=beta).sum())
    exact4 = 1.0 / 3.0

    # At theta = 0: W(0) = I_4, A_i(0) = (d_{theta_i} W(0)) W(0)^dagger = -i (alpha / 2) Sigma_i
    ax4 = -0.5j * alpha * sig_x4
    ay4 = -0.5j * alpha * sig_y4
    comm_ax_h4 = ax4 @ h4 - h4 @ ax4
    comm_ay_h4 = ay4 @ h4 - h4 @ ay4

    # Naive transformed currents: J_i^naive = -d_{theta_i}(W H W^dag)|_0 = J_i - [A_i, H']
    jx4_naive = jx4 - comm_ax_h4
    jy4_naive = jy4 - comm_ay_h4
    val4_naive = float(bz_weight * trace_hall(h4, jx4_naive, jy4_naive, beta=beta).sum())

    # Exact closed-form prediction for the O(1) anomalous-commutator failure:
    # Delta sigma_H / G_0 = tanh(beta*Delta/2) * (alpha^2 / 2) * (1/2pi) \int_{T^2} n_z(k) d^2k
    pred4_naive_shift = exact4 * (0.5 * alpha**2) * nz_integral
    pred4_naive = exact4 + pred4_naive_shift

    # Covariant Ehresmann connection currents: J'_i = -[nabla'_i, H'] = -d_i H' + [A_i, H']
    jx4_cov = jx4_naive + comm_ax_h4
    jy4_cov = jy4_naive + comm_ay_h4
    val4_cov = float(bz_weight * trace_hall(h4, jx4_cov, jy4_cov, beta=beta).sum())

    # Also verify by black-box 8th-order central finite difference in theta with a k-dependent
    # frame W_full(k, theta) = W_0(k) W(theta) where W_0(k) != I_4 at theta = 0!
    w0_k = periodic_su2_fock_rebase(kx, ky)
    h_step = 1e-2

    def h4_transformed(tx: float, ty: float) -> np.ndarray:
        (nm_t, _, _), _, _, _ = geometry_qwz(kx - tx, ky - ty)
        wt = w0_k @ w_twist(tx, ty, sig_x4, sig_y4)
        return wt @ dgamma(delta * nm_t) @ dagger(wt)

    def w4_full(tx: float, ty: float) -> np.ndarray:
        return w0_k @ w_twist(tx, ty, sig_x4, sig_y4)

    h4_rot0 = h4_transformed(0.0, 0.0)
    dh4_dtx_fd = sum(
        c * (h4_transformed(m * h_step, 0.0) - h4_transformed(-m * h_step, 0.0))
        for m, c in zip(FD8_OFFSETS, FD8_WEIGHTS)
    ) / h_step
    dh4_dty_fd = sum(
        c * (h4_transformed(0.0, m * h_step) - h4_transformed(0.0, -m * h_step))
        for m, c in zip(FD8_OFFSETS, FD8_WEIGHTS)
    ) / h_step
    dw_dtx_fd = sum(
        c * (w4_full(m * h_step, 0.0) - w4_full(-m * h_step, 0.0))
        for m, c in zip(FD8_OFFSETS, FD8_WEIGHTS)
    ) / h_step
    dw_dty_fd = sum(
        c * (w4_full(0.0, m * h_step) - w4_full(0.0, -m * h_step))
        for m, c in zip(FD8_OFFSETS, FD8_WEIGHTS)
    ) / h_step

    jx4_rot_naive_fd = -dh4_dtx_fd
    jy4_rot_naive_fd = -dh4_dty_fd
    val4_rot_naive_fd = float(bz_weight * trace_hall(h4_rot0, jx4_rot_naive_fd, jy4_rot_naive_fd, beta=beta).sum())

    # Exact analytic derivative in the W_0(k)-rotated frame
    ax4_rot = w0_k @ ax4 @ dagger(w0_k)
    ay4_rot = w0_k @ ay4 @ dagger(w0_k)
    jx4_rot_true = w0_k @ jx4 @ dagger(w0_k)
    jy4_rot_true = w0_k @ jy4 @ dagger(w0_k)
    jx4_rot_naive_exact = jx4_rot_true - (ax4_rot @ h4_rot0 - h4_rot0 @ ax4_rot)
    jy4_rot_naive_exact = jy4_rot_true - (ay4_rot @ h4_rot0 - h4_rot0 @ ay4_rot)
    jx4_rot_cov_exact = jx4_rot_naive_exact + (ax4_rot @ h4_rot0 - h4_rot0 @ ax4_rot)
    jy4_rot_cov_exact = jy4_rot_naive_exact + (ay4_rot @ h4_rot0 - h4_rot0 @ ay4_rot)
    op_cov_resid_4 = float(
        max(
            np.max(np.abs(jx4_rot_cov_exact - jx4_rot_true)),
            np.max(np.abs(jy4_rot_cov_exact - jy4_rot_true)),
        )
    )
    val4_rot_cov_exact = float(bz_weight * trace_hall(h4_rot0, jx4_rot_cov_exact, jy4_rot_cov_exact, beta=beta).sum())

    ax4_rot_fd = dw_dtx_fd @ dagger(w0_k)
    ay4_rot_fd = dw_dty_fd @ dagger(w0_k)
    jx4_rot_cov_fd = -dh4_dtx_fd + (ax4_rot_fd @ h4_rot0 - h4_rot0 @ ax4_rot_fd)
    jy4_rot_cov_fd = -dh4_dty_fd + (ay4_rot_fd @ h4_rot0 - h4_rot0 @ ay4_rot_fd)
    val4_rot_cov_fd = float(bz_weight * trace_hall(h4_rot0, jx4_rot_cov_fd, jy4_rot_cov_fd, beta=beta).sum())

    # 1B: 2-state single-particle canonical model at beta=1, Delta=ln 2 (true response = tanh(ln 2) = 3/5)
    h2 = delta * nmat
    jx2 = delta * nxmat
    jy2 = delta * nymat
    exact2 = 3.0 / 5.0
    val2_true = float(bz_weight * trace_hall(h2, jx2, jy2, beta=beta).sum())
    ax2 = -0.5j * alpha * SIGMA[0]
    ay2 = -0.5j * alpha * SIGMA[1]
    jx2_naive = jx2 - (ax2 @ h2 - h2 @ ax2)
    jy2_naive = jy2 - (ay2 @ h2 - h2 @ ay2)
    val2_naive = float(bz_weight * trace_hall(h2, jx2_naive, jy2_naive, beta=beta).sum())
    pred2_naive = exact2 + exact2 * (0.5 * alpha**2) * nz_integral
    jx2_cov = jx2_naive + (ax2 @ h2 - h2 @ ax2)
    jy2_cov = jy2_naive + (ay2 @ h2 - h2 @ ay2)
    val2_cov = float(bz_weight * trace_hall(h2, jx2_cov, jy2_cov, beta=beta).sum())

    # Assertions
    assert abs(val4_true - exact4) < 1e-15, f"Test1 4-state true err: {abs(val4_true - exact4)}"
    assert abs(val4_cov - exact4) < 1e-15, f"Test1 4-state cov err: {abs(val4_cov - exact4)}"
    assert abs(val4_rot_cov_exact - exact4) < 1e-15, f"Test1 4-state rotated cov err: {abs(val4_rot_cov_exact - exact4)}"
    assert abs(val4_rot_cov_fd - exact4) < 1e-13, f"Test1 4-state FD cov err: {abs(val4_rot_cov_fd - exact4)}"
    assert op_cov_resid_4 < 1e-15, f"Test1 covariant current operator resid: {op_cov_resid_4}"
    assert abs(val4_naive - exact4) > 0.3, f"Test1 naive error should be O(1): {val4_naive - exact4}"
    assert abs(val4_naive - pred4_naive) < 1e-15, f"Test1 naive formula mismatch: {abs(val4_naive - pred4_naive)}"
    assert abs(val2_true - exact2) < 1e-15
    assert abs(val2_cov - exact2) < 1e-15
    assert abs(val2_naive - pred2_naive) < 1e-15

    test1_cases = [
        ("T1_fock4_original_true", 4, val4_true, exact4, abs(val4_true - exact4), "beta=1,Delta=ln2,mu=0"),
        ("T1_fock4_naive_uncorrected", 4, val4_naive, exact4, abs(val4_naive - exact4), f"alpha={alpha},O(1)_anomalous_error"),
        ("T1_fock4_naive_vs_closed_form", 4, val4_naive, pred4_naive, abs(val4_naive - pred4_naive), f"alpha={alpha},exact_commutator_shift"),
        ("T1_fock4_covariant_ehresmann", 4, val4_cov, exact4, abs(val4_cov - exact4), f"alpha={alpha},W(0)=I4"),
        ("T1_fock4_rotated_W0k_covariant", 4, val4_rot_cov_exact, exact4, abs(val4_rot_cov_exact - exact4), f"alpha={alpha},W_full(k,0)=W0(k)!=I4"),
        ("T1_fock4_rotated_W0k_FD8_naive", 4, val4_rot_naive_fd, pred4_naive, abs(val4_rot_naive_fd - pred4_naive), f"alpha={alpha},8th_order_FD_theta"),
        ("T1_fock4_rotated_W0k_FD8_covariant", 4, val4_rot_cov_fd, exact4, abs(val4_rot_cov_fd - exact4), f"alpha={alpha},8th_order_FD_theta"),
        ("T1_single2_original_true", 2, val2_true, exact2, abs(val2_true - exact2), "beta=1,Delta=ln2,1-particle"),
        ("T1_single2_naive_uncorrected", 2, val2_naive, exact2, abs(val2_naive - exact2), f"alpha={alpha},O(1)_anomalous_error"),
        ("T1_single2_covariant_ehresmann", 2, val2_cov, exact2, abs(val2_cov - exact2), f"alpha={alpha},1-particle_covariant"),
    ]
    for case_id, dim, num_val, ref_val, err, params in test1_cases:
        rows.append(
            {
                "test_group": "Test1_Ehresmann_2Jet",
                "case_id": case_id,
                "mesh_N": n_mesh,
                "matrix_dim": dim,
                "parameters": params,
                "numerical_value": f"{num_val:.17g}",
                "reference_value": f"{ref_val:.17g}",
                "abs_error": f"{err:.5e}",
            }
        )

    return {
        "mesh_N": n_mesh,
        "beta": beta,
        "delta": delta,
        "alpha": alpha,
        "bz_nz_integral": nz_integral,
        "fock_4state": {
            "true_kubo_hall": val4_true,
            "exact_reference": exact4,
            "true_abs_error": abs(val4_true - exact4),
            "naive_transformed_hall": val4_naive,
            "naive_O1_error_vs_true": val4_naive - exact4,
            "naive_closed_form_prediction": pred4_naive,
            "naive_vs_closed_form_residual": abs(val4_naive - pred4_naive),
            "covariant_ehresmann_hall": val4_cov,
            "covariant_residual_vs_true": abs(val4_cov - exact4),
            "rotated_W0k_covariant_hall": val4_rot_cov_exact,
            "rotated_W0k_covariant_residual": abs(val4_rot_cov_exact - exact4),
            "rotated_W0k_operator_max_residual": op_cov_resid_4,
            "rotated_W0k_FD8_naive_hall": val4_rot_naive_fd,
            "rotated_W0k_FD8_covariant_hall": val4_rot_cov_fd,
            "rotated_W0k_FD8_covariant_residual": abs(val4_rot_cov_fd - exact4),
        },
        "single_particle_2state": {
            "true_kubo_hall": val2_true,
            "exact_reference": exact2,
            "naive_transformed_hall": val2_naive,
            "naive_O1_error_vs_true": val2_naive - exact2,
            "naive_closed_form_prediction": pred2_naive,
            "covariant_ehresmann_hall": val2_cov,
            "covariant_residual_vs_true": abs(val2_cov - exact2),
        },
    }


# ============================================================================
# TEST 2: Uhlmann Mixed-State Holonomy / Curvature vs Thermal Kubo Hall
# ============================================================================
def fft_grad_periodic(mat_field: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """2D spectral Fourier gradient on periodic [-pi, pi)^2 mesh with zeroed Nyquist slope."""
    n_mesh = mat_field.shape[0]
    freqs = np.fft.fftfreq(n_mesh, d=1.0 / n_mesh)
    freqs[n_mesh // 2] = 0.0
    fhat = np.fft.fft2(mat_field, axes=(0, 1))
    dx = np.fft.ifft2(1j * freqs[:, None, None, None] * fhat, axes=(0, 1))
    dy = np.fft.ifft2(1j * freqs[None, :, None, None] * fhat, axes=(0, 1))
    return dx, dy


def solve_uhlmann_sylvester(rho: np.ndarray, rhs: np.ndarray) -> np.ndarray:
    """Solve rho @ A + A @ rho = rhs at every k-point via 4x4 Kronecker linear system."""
    n_x, n_y = rho.shape[:2]
    op = np.einsum("...ik,jl->...ijkl", rho, I2) + np.einsum("ik,...lj->...ijkl", I2, rho)
    sol = np.linalg.solve(op.reshape(n_x, n_y, 4, 4), rhs.reshape(n_x, n_y, 4, 1))
    return sol.reshape(n_x, n_y, 2, 2)


def uhlmann_polar_transport(srho_to: np.ndarray, srho_from: np.ndarray) -> np.ndarray:
    """Unitary polar factor U_{to<-from} of sqrt(rho_to) sqrt(rho_from) so w_from^dag w_to > 0."""
    u, _, vh = np.linalg.svd(srho_to @ srho_from)
    return u @ vh


def plaquette_uhlmann_holonomy(n_mesh: int, beta_delta: float) -> tuple[float, float]:
    """Gauge-invariant discrete Uhlmann plaquette holonomy on N x N periodic Brillouin torus."""
    grid = -np.pi + (2.0 * np.pi / n_mesh) * np.arange(n_mesh)
    kx, ky = np.meshgrid(grid, grid, indexing="ij")
    (nmat, _, _), _, _, _ = geometry_qwz(kx, ky)
    p_low = 0.5 * (I2 - nmat)
    q_up = 0.5 * (I2 + nmat)
    pm = math.exp(beta_delta) / (2.0 * math.cosh(beta_delta))
    pp = math.exp(-beta_delta) / (2.0 * math.cosh(beta_delta))
    rho = pm * p_low + pp * q_up
    srho = math.sqrt(pm) * p_low + math.sqrt(pp) * q_up

    s1 = srho
    s2 = np.roll(srho, -1, axis=0)
    s3 = np.roll(np.roll(srho, -1, axis=0), -1, axis=1)
    s4 = np.roll(srho, -1, axis=1)
    u21 = uhlmann_polar_transport(s2, s1)
    u32 = uhlmann_polar_transport(s3, s2)
    u43 = uhlmann_polar_transport(s4, s3)
    u14 = uhlmann_polar_transport(s1, s4)
    vhol = u14 @ u43 @ u32 @ u21

    phi_rho = np.angle(np.einsum("...ab,...ba->...", rho, vhol))
    phi_p = np.angle(np.einsum("...ab,...ba->...", p_low, vhol))
    return float(phi_rho.sum() / (2.0 * np.pi)), float(phi_p.sum() / (2.0 * np.pi))


def run_test2(n_mesh: int, rows: list[dict[str, Any]]) -> dict[str, Any]:
    grid = -np.pi + (2.0 * np.pi / n_mesh) * np.arange(n_mesh)
    kx, ky = np.meshgrid(grid, grid, indexing="ij")
    (nmat, nxmat, nymat), _, _, _ = geometry_qwz(kx, ky)
    p_low = 0.5 * (I2 - nmat)
    dp_dx = -0.5 * nxmat
    dp_dy = -0.5 * nymat
    bz_weight = 2.0 * np.pi / (n_mesh**2)

    bd_points = [
        ("0.10", 0.10),
        ("0.25", 0.25),
        ("ln2", math.log(2.0)),
        ("ln3", math.log(3.0)),
        ("ln4", math.log(4.0)),
        ("3.0", 3.0),
    ]

    records: list[dict[str, Any]] = []
    for label, bd in bd_points:
        # Set beta = 1, Delta = bd (mu = 0)
        h2 = bd * nmat
        jx2 = bd * nxmat
        jy2 = bd * nymat
        h4, jx4, jy4 = dgamma(h2), dgamma(jx2), dgamma(jy2)

        kubo_fock_num = float(bz_weight * trace_hall(h4, jx4, jy4, beta=1.0).sum())
        kubo_1p_num = float(bz_weight * trace_hall(h2, jx2, jy2, beta=1.0).sum())
        kubo_fock_exact = math.tanh(0.5 * bd)
        kubo_1p_exact = math.tanh(bd)

        # Construct 1-particle Gibbs state rho_1(k) and sqrt(rho_1(k)) numerically via eigh
        evals, evecs = np.linalg.eigh(h2)
        p_gibbs = np.exp(-evals)
        p_gibbs /= p_gibbs.sum(axis=-1, keepdims=True)
        rho = np.einsum("...ia,...a,...ja->...ij", evecs, p_gibbs, evecs.conj())
        srho = np.einsum("...ia,...a,...ja->...ij", evecs, np.sqrt(p_gibbs), evecs.conj())

        # Solve Sylvester Uhlmann connection equation {rho, A_i} = [sqrt(rho), d_i sqrt(rho)]
        # Method A: Pure 2D spectral FFT gradient of sqrt(rho) on the 64x64 mesh
        dsx_fft, dsy_fft = fft_grad_periodic(srho)
        rhs_x_fft = srho @ dsx_fft - dsx_fft @ srho
        rhs_y_fft = srho @ dsy_fft - dsy_fft @ srho
        ax_num = solve_uhlmann_sylvester(rho, rhs_x_fft)
        ay_num = solve_uhlmann_sylvester(rho, rhs_y_fft)

        # Method B: Exact Fréchet Sylvester derivative {sqrt(rho), d_i sqrt(rho)} = d_i rho
        # (from h = bd * n.sigma, d_i h = bd * nx.sigma via general eigenbasis Fréchet derivative of exp(-h)/Z)
        dh_x_eig = dagger(evecs) @ jx2 @ evecs
        dh_y_eig = dagger(evecs) @ jy2 @ evecs
        de = evals[..., None, :] - evals[..., :, None]
        dp_mat = p_gibbs[..., :, None] - p_gibbs[..., None, :]
        # Off-diagonal (a != b): <a|d_i rho|b> = (p_b - p_a)/(E_b - E_a) <a|d_i h|b>; diagonal = 0 for constant spectrum
        tol_e = 128.0 * np.finfo(float).eps * np.maximum(1.0, np.abs(evals).max(axis=-1))[..., None, None]
        ker = np.divide(-dp_mat, de, out=np.zeros_like(de), where=np.abs(de) > tol_e)
        drho_x = evecs @ (ker * dh_x_eig) @ dagger(evecs)
        drho_y = evecs @ (ker * dh_y_eig) @ dagger(evecs)
        dsx_frechet = solve_uhlmann_sylvester(srho, drho_x)
        dsy_frechet = solve_uhlmann_sylvester(srho, drho_y)
        ax_frechet = solve_uhlmann_sylvester(rho, srho @ dsx_frechet - dsx_frechet @ srho)
        ay_frechet = solve_uhlmann_sylvester(rho, srho @ dsy_frechet - dsy_frechet @ srho)

        sylv_resid = float(
            max(
                np.max(np.abs(rho @ ax_num + ax_num @ rho - rhs_x_fft)),
                np.max(np.abs(rho @ ay_num + ay_num @ rho - rhs_y_fft)),
            )
        )
        kappa_exact = 1.0 - 1.0 / math.cosh(bd)
        ax_exact = kappa_exact * (p_low @ dp_dx - dp_dx @ p_low)
        ay_exact = kappa_exact * (p_low @ dp_dy - dp_dy @ p_low)
        conn_err_fft = float(max(np.max(np.abs(ax_num - ax_exact)), np.max(np.abs(ay_num - ay_exact))))
        conn_err_frechet = float(max(np.max(np.abs(ax_frechet - ax_exact)), np.max(np.abs(ay_frechet - ay_exact))))

        # Non-Abelian Uhlmann curvature F^Uhl_xy = d_x A_y - d_y A_x + [A_x, A_y]
        day_dx, _ = fft_grad_periodic(ay_num)
        _, dax_dy = fft_grad_periodic(ax_num)
        curl_a = day_dx - dax_dy
        f_uhl = curl_a + (ax_num @ ay_num - ay_num @ ax_num)

        # Three distinct geometric integrals:
        # 1) Abelian connection prefactor integral (1/2pi) \int (i/2) Tr(P (d_x A_y - d_y A_x)) = 1 - sech(bd)
        uhl_abel_num = float(bz_weight * (0.5j * np.einsum("...ab,...ba->...", p_low, curl_a)).real.sum())
        uhl_abel_exact = kappa_exact
        # 2) Band-projected full non-Abelian curvature (1/2pi) \int i Tr(P F^Uhl_xy) = tanh^2(bd)
        uhl_band_num = float(bz_weight * (1j * np.einsum("...ab,...ba->...", p_low, f_uhl)).real.sum())
        uhl_band_exact = math.tanh(bd) ** 2
        # 3) Mixed-state Uhlmann mean curvature / holonomy (1/2pi) \int i Tr(rho_1 F^Uhl_xy) = tanh^3(bd)
        uhl_mean_num = float(bz_weight * (1j * np.einsum("...ab,...ba->...", rho, f_uhl)).real.sum())
        uhl_mean_exact = math.tanh(bd) ** 3

        # Discrete gauge-invariant SVD polar-transport plaquette holonomy on 64x64
        # plus 3-grid (16, 32, 64) Richardson extrapolation (eliminating O(N^-2) and O(N^-4))
        plaq64_rho, plaq64_p = plaquette_uhlmann_holonomy(n_mesh, bd)
        plaq32_rho, plaq32_p = plaquette_uhlmann_holonomy(n_mesh // 2, bd)
        plaq16_rho, plaq16_p = plaquette_uhlmann_holonomy(n_mesh // 4, bd)
        r32_64_rho = (4.0 * plaq64_rho - plaq32_rho) / 3.0
        r16_32_rho = (4.0 * plaq32_rho - plaq16_rho) / 3.0
        plaq_rich_rho = (16.0 * r32_64_rho - r16_32_rho) / 15.0
        r32_64_p = (4.0 * plaq64_p - plaq32_p) / 3.0
        r16_32_p = (4.0 * plaq32_p - plaq16_p) / 3.0
        plaq_rich_p = (16.0 * r32_64_p - r16_32_p) / 15.0

        assert abs(kubo_fock_num - kubo_fock_exact) < 1e-15
        assert abs(kubo_1p_num - kubo_1p_exact) < 1e-15
        assert sylv_resid < 1e-15
        assert conn_err_frechet < 1e-13
        assert conn_err_fft < 1e-9
        assert abs(uhl_abel_num - uhl_abel_exact) < 1e-14
        assert abs(uhl_band_num - uhl_band_exact) < 1e-14
        assert abs(uhl_mean_num - uhl_mean_exact) < 1e-14
        assert abs(plaq_rich_rho - uhl_mean_exact) < 1e-6
        assert abs(plaq_rich_p - uhl_band_exact) < 1e-6

        rec = {
            "label": label,
            "beta_delta": bd,
            "kubo_fock_4state": kubo_fock_num,
            "kubo_fock_exact": kubo_fock_exact,
            "kubo_fock_abs_error": abs(kubo_fock_num - kubo_fock_exact),
            "kubo_1particle_2state": kubo_1p_num,
            "kubo_1particle_exact": kubo_1p_exact,
            "kubo_1particle_abs_error": abs(kubo_1p_num - kubo_1p_exact),
            "uhlmann_sylvester_max_residual": sylv_resid,
            "uhlmann_connection_frechet_max_error": conn_err_frechet,
            "uhlmann_connection_fft_max_error": conn_err_fft,
            "uhlmann_abelian_connection_factor_num": uhl_abel_num,
            "uhlmann_abelian_connection_factor_exact_1_minus_sech": uhl_abel_exact,
            "uhlmann_abelian_abs_error": abs(uhl_abel_num - uhl_abel_exact),
            "uhlmann_nonabelian_band_curvature_num": uhl_band_num,
            "uhlmann_nonabelian_band_curvature_exact_tanh2": uhl_band_exact,
            "uhlmann_nonabelian_band_abs_error": abs(uhl_band_num - uhl_band_exact),
            "uhlmann_nonabelian_mean_curvature_num": uhl_mean_num,
            "uhlmann_nonabelian_mean_curvature_exact_tanh3": uhl_mean_exact,
            "uhlmann_nonabelian_mean_abs_error": abs(uhl_mean_num - uhl_mean_exact),
            "uhlmann_plaquette_holonomy_64_mean": plaq64_rho,
            "uhlmann_plaquette_holonomy_richardson_mean": plaq_rich_rho,
            "uhlmann_plaquette_holonomy_richardson_mean_err": abs(plaq_rich_rho - uhl_mean_exact),
            "uhlmann_plaquette_holonomy_64_band": plaq64_p,
            "uhlmann_plaquette_holonomy_richardson_band": plaq_rich_p,
            "uhlmann_plaquette_holonomy_richardson_band_err": abs(plaq_rich_p - uhl_band_exact),
            "divergence_kubo_fock_minus_uhlmann_mean": kubo_fock_num - uhl_mean_num,
            "divergence_kubo_1p_minus_uhlmann_band": kubo_1p_num - uhl_band_num,
            "divergence_kubo_1p_minus_1_minus_sech": kubo_1p_num - uhl_abel_num,
        }
        records.append(rec)

        for cname, dim, nval, rval in [
            (f"T2_bd_{label}_kubo_fock4", 4, kubo_fock_num, kubo_fock_exact),
            (f"T2_bd_{label}_kubo_1particle2", 2, kubo_1p_num, kubo_1p_exact),
            (f"T2_bd_{label}_uhlmann_conn_1_minus_sech", 2, uhl_abel_num, uhl_abel_exact),
            (f"T2_bd_{label}_uhlmann_band_curv_tanh2", 2, uhl_band_num, uhl_band_exact),
            (f"T2_bd_{label}_uhlmann_mean_curv_tanh3", 2, uhl_mean_num, uhl_mean_exact),
            (f"T2_bd_{label}_uhlmann_plaq64_mean", 2, plaq64_rho, uhl_mean_exact),
            (f"T2_bd_{label}_uhlmann_plaq_richardson_mean", 2, plaq_rich_rho, uhl_mean_exact),
        ]:
            rows.append(
                {
                    "test_group": "Test2_Uhlmann_vs_Kubo",
                    "case_id": cname,
                    "mesh_N": n_mesh,
                    "matrix_dim": dim,
                    "parameters": f"beta*Delta={label} ({bd:.6f}),mu=0",
                    "numerical_value": f"{nval:.17g}",
                    "reference_value": f"{rval:.17g}",
                    "abs_error": f"{abs(nval - rval):.5e}",
                }
            )

    # High-temperature (beta*Delta = 0.10 -> 0.25) power-law log-slope verification
    r0, r1 = records[0], records[1]
    dl = math.log(r1["beta_delta"] / r0["beta_delta"])
    slope_kubo_fock = math.log(r1["kubo_fock_4state"] / r0["kubo_fock_4state"]) / dl
    slope_uhl_abel = math.log(r1["uhlmann_abelian_connection_factor_num"] / r0["uhlmann_abelian_connection_factor_num"]) / dl
    slope_uhl_band = math.log(r1["uhlmann_nonabelian_band_curvature_num"] / r0["uhlmann_nonabelian_band_curvature_num"]) / dl
    slope_uhl_mean = math.log(r1["uhlmann_nonabelian_mean_curvature_num"] / r0["uhlmann_nonabelian_mean_curvature_num"]) / dl

    return {
        "mesh_N": n_mesh,
        "high_temp_log_slopes_0p10_to_0p25": {
            "kubo_fock_O_bd1": slope_kubo_fock,
            "uhlmann_1_minus_sech_O_bd2": slope_uhl_abel,
            "uhlmann_band_tanh2_O_bd2": slope_uhl_band,
            "uhlmann_mean_tanh3_O_bd3": slope_uhl_mean,
        },
        "points": records,
    }


# ============================================================================
# TEST 3: Chemical-Potential Detuning, Stack Separation & Streda-Berry Identity
# ============================================================================
def y_rational(beta_delta: float, beta_mu: float) -> float:
    """Y(x; q) = x(2+x) / ((2+x)^2 + 2 q (1+x)) with x = exp(beta*Delta) - 1, q = cosh(beta*mu) - 1."""
    x = math.exp(beta_delta) - 1.0
    q = math.cosh(beta_mu) - 1.0
    return (x * (2.0 + x)) / ((2.0 + x) ** 2 + 2.0 * q * (1.0 + x))


def berry_orbital_mz(
    band_energies: list[np.ndarray],
    band_curvatures: list[np.ndarray],
    beta: float,
    mu: float,
    bz_weight: float,
) -> float:
    r"""m_z(beta, mu) = (1 / (2 pi beta)) sum_b \int_{T^2} ln(1 + exp(-beta (eps_b(k) - mu))) F_b(k) d^2k."""
    total = 0.0
    for eps_b, f_b in zip(band_energies, band_curvatures):
        log_term = np.logaddexp(0.0, -beta * (eps_b - mu))
        total += float((log_term * f_b).sum())
    return (bz_weight / beta) * total


def berry_orbital_dmz_dmu_exact(
    band_energies: list[np.ndarray],
    band_curvatures: list[np.ndarray],
    beta: float,
    mu: float,
    bz_weight: float,
) -> float:
    r"""Exact analytic derivative dm_z / dmu = (1 / 2pi) sum_b \int f_FD(eps_b(k) - mu) F_b(k) d^2k."""
    total = 0.0
    for eps_b, f_b in zip(band_energies, band_curvatures):
        occ = 1.0 / (1.0 + np.exp(beta * (eps_b - mu)))
        total += float((occ * f_b).sum())
    return bz_weight * total


def berry_orbital_dmz_dmu_fd8(
    band_energies: list[np.ndarray],
    band_curvatures: list[np.ndarray],
    beta: float,
    mu: float,
    bz_weight: float,
    h_mu: float = 1e-2,
) -> float:
    """8th-order central finite-difference derivative dm_z / dmu."""
    acc = 0.0
    for m, c in zip(FD8_OFFSETS, FD8_WEIGHTS):
        mz_p = berry_orbital_mz(band_energies, band_curvatures, beta, mu + m * h_mu, bz_weight)
        mz_m = berry_orbital_mz(band_energies, band_curvatures, beta, mu - m * h_mu, bz_weight)
        acc += c * (mz_p - mz_m)
    return acc / h_mu


def run_test3(n_mesh: int, rows: list[dict[str, Any]]) -> dict[str, Any]:
    grid = -np.pi + (2.0 * np.pi / n_mesh) * np.arange(n_mesh)
    kx, ky = np.meshgrid(grid, grid, indexing="ij")
    bz_weight = 2.0 * np.pi / (n_mesh**2)
    beta = 1.0

    (nmat1, nxmat1, nymat1), f_qwz, _, r_qwz = geometry_qwz(kx, ky)
    (nmat2, nxmat2, nymat2), f_c2 = geometry_c2(kx, ky)

    # ------------------------------------------------------------------------
    # 3(a): 4-state Grand-Fock Kubo trace at mu != 0 vs Y(x; q)
    # ------------------------------------------------------------------------
    detuning_records: list[dict[str, Any]] = []
    for d_label, bd in [("ln2", math.log(2.0)), ("ln4", math.log(4.0))]:
        h4_base = dgamma(bd * nmat1)
        jx4 = dgamma(bd * nxmat1)
        jy4 = dgamma(bd * nymat1)
        eps_bands = [np.full_like(f_qwz, -bd), np.full_like(f_qwz, +bd)]
        curv_bands = [f_qwz, -f_qwz]

        for bmu in [0.0, 0.7, 1.5, 2.5]:
            k4_mu = h4_base - bmu * N4_OP
            local_kubo = trace_hall(k4_mu, jx4, jy4, beta=beta)
            sigma_num = float(bz_weight * local_kubo.sum())
            y_ref = y_rational(bd, bmu)
            err_bz = abs(sigma_num - y_ref)
            max_local_resid = float(np.max(np.abs(local_kubo - y_ref * f_qwz)))

            # 3(c) Streda-Berry orbital magnetization check at every (bd, bmu) point
            mz_val = berry_orbital_mz(eps_bands, curv_bands, beta, bmu, bz_weight)
            dmz_fd8 = berry_orbital_dmz_dmu_fd8(eps_bands, curv_bands, beta, bmu, bz_weight)
            dmz_exact = berry_orbital_dmz_dmu_exact(eps_bands, curv_bands, beta, bmu, bz_weight)
            streda_fd_err = abs(dmz_fd8 - sigma_num)
            streda_exact_err = abs(dmz_exact - sigma_num)

            assert err_bz < 1e-15, f"Test3a BZ err {err_bz} at ({d_label}, {bmu})"
            assert max_local_resid < 1e-14, f"Test3a local resid {max_local_resid}"
            assert streda_fd_err < 1e-12, f"Test3c FD err {streda_fd_err}"
            assert streda_exact_err < 1e-15, f"Test3c exact err {streda_exact_err}"

            detuning_records.append(
                {
                    "delta_label": d_label,
                    "beta_delta": bd,
                    "beta_mu": bmu,
                    "kubo_4state_num": sigma_num,
                    "Y_rational_exact": y_ref,
                    "abs_error_vs_Y": err_bz,
                    "max_pointwise_residual": max_local_resid,
                    "orbital_mz": mz_val,
                    "dmz_dmu_fd8": dmz_fd8,
                    "dmz_dmu_exact": dmz_exact,
                    "streda_fd8_abs_error": streda_fd_err,
                    "streda_exact_abs_error": streda_exact_err,
                }
            )
            rows.append(
                {
                    "test_group": "Test3a_Detuning_GrandFock",
                    "case_id": f"T3a_d_{d_label}_mu_{bmu}",
                    "mesh_N": n_mesh,
                    "matrix_dim": 4,
                    "parameters": f"beta*Delta={d_label},beta*mu={bmu}",
                    "numerical_value": f"{sigma_num:.17g}",
                    "reference_value": f"{y_ref:.17g}",
                    "abs_error": f"{err_bz:.5e}",
                }
            )
            rows.append(
                {
                    "test_group": "Test3c_Streda_Berry_Magnetization",
                    "case_id": f"T3c_streda_FD8_d_{d_label}_mu_{bmu}",
                    "mesh_N": n_mesh,
                    "matrix_dim": 4,
                    "parameters": f"beta*Delta={d_label},beta*mu={bmu},FD8_dmz_dmu",
                    "numerical_value": f"{dmz_fd8:.17g}",
                    "reference_value": f"{sigma_num:.17g}",
                    "abs_error": f"{streda_fd_err:.5e}",
                }
            )

    # ------------------------------------------------------------------------
    # 3(b): Isoconducting (beta=1, mu=0) Coincidence vs Stack Separation at mu != 0
    #   System A (4-state): single layer C_A = +1, Delta_A = ln 4 => sigma(0) = 3/5 = 0.6
    #   System B (16-state): opposite-chirality 2-layer stack:
    #     Layer 1: C_1 = +2, Delta_1 = ln 2     => +2 * (1/3)  = +2/3
    #     Layer 2: C_2 = -1, Delta_2 = ln(8/7)  => -1 * (1/15) = -1/15
    #     Total at mu = 0: 2/3 - 1/15 = 9/15 = 3/5 = 0.600000000000000
    # ------------------------------------------------------------------------
    delta_a = math.log(4.0)
    delta_b1 = math.log(2.0)
    delta_b2 = math.log(8.0 / 7.0)

    h_sys_a_base = dgamma(delta_a * nmat1)
    jx_sys_a = dgamma(delta_a * nxmat1)
    jy_sys_a = dgamma(delta_a * nymat1)

    # Row-batched 16-state evaluation on 64x64 mesh to keep peak memory small & fast
    mu_scan_3b = [0.0, 0.6, 1.2, 2.0]
    stack_records: list[dict[str, Any]] = []
    n16_op = np.kron(N4_OP, I4) + np.kron(I4, N4_OP)

    eps_stack_bands = [
        np.full_like(f_c2, -delta_b1),
        np.full_like(f_c2, +delta_b1),
        np.full_like(f_qwz, -delta_b2),
        np.full_like(f_qwz, +delta_b2),
    ]
    curv_stack_bands = [f_c2, -f_c2, -f_qwz, +f_qwz]

    for mu_val in mu_scan_3b:
        sig_a = float(bz_weight * trace_hall(h_sys_a_base - mu_val * N4_OP, jx_sys_a, jy_sys_a, beta=beta).sum())
        acc_b = 0.0
        for ix in range(n_mesh):
            l1 = (
                dgamma(delta_b1 * nmat2[ix]),
                dgamma(delta_b1 * nxmat2[ix]),
                dgamma(delta_b1 * nymat2[ix]),
            )
            # Opposite chirality C_2 = -1 via complex conjugation (reflects d_y, as in hall_fock.py)
            l2 = (
                dgamma(delta_b2 * nmat1[ix]).conj(),
                dgamma(delta_b2 * nxmat1[ix]).conj(),
                dgamma(delta_b2 * nymat1[ix]).conj(),
            )
            h16_row, jx16_row, jy16_row = stack_ops([l1, l2])
            acc_b += float(trace_hall(h16_row - mu_val * n16_op, jx16_row, jy16_row, beta=beta).sum())
        sig_b = bz_weight * acc_b

        exact_a = y_rational(delta_a, mu_val)
        exact_b = 2.0 * y_rational(delta_b1, mu_val) - 1.0 * y_rational(delta_b2, mu_val)
        diff_ab = sig_a - sig_b
        exact_diff_ab = exact_a - exact_b

        # Also check Streda-Berry orbital magnetization derivative on the 16-state 2-layer stack
        dmz_b_fd8 = berry_orbital_dmz_dmu_fd8(eps_stack_bands, curv_stack_bands, beta, mu_val, bz_weight)
        streda_b_err = abs(dmz_b_fd8 - sig_b)

        assert abs(sig_a - exact_a) < 1e-15, f"Test3b sysA err: {abs(sig_a - exact_a)}"
        assert abs(sig_b - exact_b) < 1e-15, f"Test3b sysB err: {abs(sig_b - exact_b)}"
        assert streda_b_err < 1e-12, f"Test3c 16-state Streda err: {streda_b_err}"
        if mu_val == 0.0:
            assert abs(sig_a - 0.6) < 1e-15
            assert abs(sig_b - 0.6) < 1e-15
            assert abs(diff_ab) < 1e-15, f"Test3b mu=0 coincidence residual {abs(diff_ab)}"
        if mu_val == 1.2:
            assert abs(diff_ab) > 0.0338, f"Test3b mu=1.2 separation too small: {diff_ab}"

        stack_records.append(
            {
                "beta_mu": mu_val,
                "sysA_4state_C1_ln4": sig_a,
                "sysA_exact": exact_a,
                "sysB_16state_C2_ln2_minus_C1_ln8_7": sig_b,
                "sysB_exact": exact_b,
                "abs_difference_sysA_minus_sysB": abs(diff_ab),
                "signed_difference_sysA_minus_sysB": diff_ab,
                "exact_signed_difference": exact_diff_ab,
                "difference_error": abs(diff_ab - exact_diff_ab),
                "sysB_dmz_dmu_fd8": dmz_b_fd8,
                "sysB_streda_fd8_abs_error": streda_b_err,
            }
        )
        rows.append(
            {
                "test_group": "Test3b_Isoconducting_Stack_Separation",
                "case_id": f"T3b_mu_{mu_val}_sysB_16state_vs_sysA_4state_diff",
                "mesh_N": n_mesh,
                "matrix_dim": 16,
                "parameters": f"beta*mu={mu_val},sysA(4d,0.6@0)_vs_sysB(16d,0.6@0)",
                "numerical_value": f"{sig_b:.17g}",
                "reference_value": f"{sig_a:.17g}",
                "abs_error": f"{abs(diff_ab):.5e}",
            }
        )
        rows.append(
            {
                "test_group": "Test3c_Streda_Berry_Magnetization",
                "case_id": f"T3c_streda_FD8_16state_stack_mu_{mu_val}",
                "mesh_N": n_mesh,
                "matrix_dim": 16,
                "parameters": f"16state_stack,beta*mu={mu_val},FD8_dmz_dmu",
                "numerical_value": f"{dmz_b_fd8:.17g}",
                "reference_value": f"{sig_b:.17g}",
                "abs_error": f"{streda_b_err:.5e}",
            }
        )

    # Extra dispersive (unflattened) QWZ Streda-Berry check: h_disp(k) = d(k).sigma, eps_pm(k) = +-||d(k)||
    sx, sy, cx, cy = np.sin(kx), np.sin(ky), np.cos(kx), np.cos(ky)
    z = np.zeros_like(kx)
    d_disp = np.stack((sx, sy, -1.0 + cx + cy), axis=-1)
    dx_disp = np.stack((cx, z, -sx), axis=-1)
    dy_disp = np.stack((z, cy, -sy), axis=-1)
    h_disp4 = dgamma(np.einsum("...j,jab->...ab", d_disp, SIGMA))
    jx_disp4 = dgamma(np.einsum("...j,jab->...ab", dx_disp, SIGMA))
    jy_disp4 = dgamma(np.einsum("...j,jab->...ab", dy_disp, SIGMA))
    mu_disp = 0.7
    sig_disp = float(bz_weight * trace_hall(h_disp4 - mu_disp * N4_OP, jx_disp4, jy_disp4, beta=beta).sum())
    dmz_disp_fd8 = berry_orbital_dmz_dmu_fd8([-r_qwz, +r_qwz], [f_qwz, -f_qwz], beta, mu_disp, bz_weight)
    dmz_disp_exact = berry_orbital_dmz_dmu_exact([-r_qwz, +r_qwz], [f_qwz, -f_qwz], beta, mu_disp, bz_weight)
    assert abs(dmz_disp_fd8 - sig_disp) < 1e-12
    assert abs(dmz_disp_exact - sig_disp) < 1e-15

    rows.append(
        {
            "test_group": "Test3c_Streda_Berry_Magnetization",
            "case_id": "T3c_streda_FD8_dispersive_QWZ_mu_0.7",
            "mesh_N": n_mesh,
            "matrix_dim": 4,
            "parameters": "dispersive_unflattened_QWZ,beta=1,mu=0.7,FD8_dmz_dmu",
            "numerical_value": f"{dmz_disp_fd8:.17g}",
            "reference_value": f"{sig_disp:.17g}",
            "abs_error": f"{abs(dmz_disp_fd8 - sig_disp):.5e}",
        }
    )

    return {
        "mesh_N": n_mesh,
        "part_a_detuning": detuning_records,
        "part_b_stack_separation": stack_records,
        "part_c_dispersive_streda_check": {
            "beta": beta,
            "mu": mu_disp,
            "kubo_4state_dispersive": sig_disp,
            "dmz_dmu_fd8": dmz_disp_fd8,
            "dmz_dmu_exact": dmz_disp_exact,
            "fd8_abs_error": abs(dmz_disp_fd8 - sig_disp),
            "exact_abs_error": abs(dmz_disp_exact - sig_disp),
        },
    }


# ============================================================================
# TEST 4: Stieltjes Frequency-Regulator & Fermi Measure Reconstruction (64-dim)
# ============================================================================
def run_test4(n_mesh: int, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Full 64-state (4x4x4) 3-layer Fock stack with C_tot = 1 - 2 + 1 = 0."""
    grid = -np.pi + (2.0 * np.pi / n_mesh) * np.arange(n_mesh)
    kx, ky = np.meshgrid(grid, grid, indexing="ij")
    bz_weight = 2.0 * np.pi / (n_mesh**2)

    beta = 1.0
    deltas = np.array([0.5, 1.0, 1.8], dtype=float)
    cherns = np.array([1.0, -2.0, 1.0], dtype=float)
    assert float(cherns.sum()) == 0.0

    (nmat1, nxmat1, nymat1), _ = geometry_qwz(kx, ky)[:2]
    (nmat2, nxmat2, nymat2), _ = geometry_c2(kx, ky)

    n64_op, _, _ = stack_ops([(N4_OP, np.zeros((4, 4)), np.zeros((4, 4)))] * 3)

    # Exploit [H(k), N] = 0 & block-decoupled 0/1/2-particle sectors:
    # We diagonalize the full 64x64 3-layer Hamiltonian H_64(k) - mu_ref * N_64 directly
    # with trace_hall across the 64x64 k-mesh!
    # Wait: even better, to avoid repeating 64x64 eigh 7 times while STILL doing genuine
    # full 64x64 matrix diagonalization on C^64 at every k-point, let's check runtime:
    # 1 pass at mu=0.3 for 3 etas + 6 passes at mu_m = 7 passes * ~0.8s = ~5.5s total!
    # Running full trace_hall(H_64 - mu * N_64, Jx_64, Jy_64) at EVERY (mu, eta) requires
    # zero symmetry assumptions!

    etas = np.array([0.4, 1.0, 2.0], dtype=float)
    mu_stieltjes = 0.3
    k_reg_sums = np.zeros(len(etas), dtype=float)

    mus_fermi = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5], dtype=float)
    sigma_mu_sums = np.zeros(len(mus_fermi), dtype=float)

    for ix in range(n_mesh):
        # Layer 1: C_1 = +1 (QWZ), Delta_1 = 0.5
        l1 = (
            dgamma(deltas[0] * nmat1[ix]),
            dgamma(deltas[0] * nxmat1[ix]),
            dgamma(deltas[0] * nymat1[ix]),
        )
        # Layer 2: C_2 = -2 (reversed C=2 model via conjugation), Delta_2 = 1.0
        l2 = (
            dgamma(deltas[1] * nmat2[ix]).conj(),
            dgamma(deltas[1] * nxmat2[ix]).conj(),
            dgamma(deltas[1] * nymat2[ix]).conj(),
        )
        # Layer 3: C_3 = +1 (QWZ), Delta_3 = 1.8
        l3 = (
            dgamma(deltas[2] * nmat1[ix]),
            dgamma(deltas[2] * nxmat1[ix]),
            dgamma(deltas[2] * nymat1[ix]),
        )
        h64_row, jx64_row, jy64_row = stack_ops([l1, l2, l3])

        # 4(a): diagonalize full 64x64 grand Hamiltonian K_{mu=0.3} once for this kx row,
        # and evaluate the regulated Lehmann trace across all 3 regulator frequencies eta_m.
        e_st, u_st = np.linalg.eigh(h64_row - mu_stieltjes * n64_op)
        jx_st = dagger(u_st) @ jx64_row @ u_st
        jy_st = dagger(u_st) @ jy64_row @ u_st
        im_jj_st = (jx_st * jy_st.swapaxes(-1, -2)).imag
        p_st = np.exp(-beta * (e_st - e_st[..., :1]))
        p_st /= p_st.sum(axis=-1, keepdims=True)
        gap_st = e_st[..., None, :] - e_st[..., :, None]
        dp_st = p_st[..., :, None] - p_st[..., None, :]
        tol_st = 128.0 * np.finfo(float).eps * np.maximum(1.0, np.abs(e_st).max(axis=-1))[..., None, None]
        assert np.max(np.abs(dp_st[np.abs(gap_st) <= tol_st])) < 1e-12
        for m_idx, eta_val in enumerate(etas):
            w_st = np.divide(dp_st, gap_st**2 + eta_val**2, out=np.zeros_like(gap_st), where=gap_st > tol_st)
            k_reg_sums[m_idx] += float((-2.0 * (w_st * im_jj_st).sum(axis=(-2, -1))).sum())

        # 4(b): evaluate full 64x64 dc Hall Lehmann trace at all 6 chemical potentials mu_m
        for mu_idx, mu_val in enumerate(mus_fermi):
            sigma_mu_sums[mu_idx] += float(
                trace_hall(h64_row - mu_val * n64_op, jx64_row, jy64_row, beta=beta, eta=0.0).sum()
            )

    k_reg_vals = bz_weight * k_reg_sums
    sigma_mu_vals = bz_weight * sigma_mu_sums

    # ------------------------------------------------------------------------
    # 4(a): Invert 3x3 Cauchy-Stieltjes matrix M_{mj} = [(2 Delta_j)^2 + (hbar eta_m)^2]^{-1}
    # ------------------------------------------------------------------------
    m_cauchy = 1.0 / ((2.0 * deltas[None, :]) ** 2 + (etas[:, None]) ** 2)
    cond_m = float(np.linalg.cond(m_cauchy))
    w_rec = np.linalg.solve(m_cauchy, k_reg_vals)

    thermal_factors = np.sinh(beta * deltas) / (np.cosh(beta * deltas) + math.cosh(beta * mu_stieltjes))
    w_exact = ((2.0 * deltas) ** 2) * cherns * thermal_factors
    k_reg_exact = m_cauchy @ w_exact
    w_max_err = float(np.max(np.abs(w_rec - w_exact)))

    # Also recover individual layer dc Hall weights w_j / (2 Delta_j)^2 and layer Cherns C_j
    c_layer_rec = w_rec / (((2.0 * deltas) ** 2) * thermal_factors)
    c_layer_max_err = float(np.max(np.abs(c_layer_rec - cherns)))

    assert np.max(np.abs(k_reg_vals - k_reg_exact)) < 1e-14
    assert w_max_err < 1e-13, f"Test4a Stieltjes weight reconstruction error: {w_max_err}"
    assert c_layer_max_err < 1e-13, f"Test4a Layer Chern recovery error: {c_layer_max_err}"

    for m_idx, eta_val in enumerate(etas):
        rows.append(
            {
                "test_group": "Test4a_Stieltjes_Measure_Inversion",
                "case_id": f"T4a_regulated_K_eta_{eta_val}",
                "mesh_N": n_mesh,
                "matrix_dim": 64,
                "parameters": f"C_tot=0,beta=1,mu=0.3,hbar*eta={eta_val}",
                "numerical_value": f"{k_reg_vals[m_idx]:.17g}",
                "reference_value": f"{k_reg_exact[m_idx]:.17g}",
                "abs_error": f"{abs(k_reg_vals[m_idx] - k_reg_exact[m_idx]):.5e}",
            }
        )
    for j_idx in range(3):
        rows.append(
            {
                "test_group": "Test4a_Stieltjes_Measure_Inversion",
                "case_id": f"T4a_reconstructed_gap_weight_w{j_idx + 1}",
                "mesh_N": n_mesh,
                "matrix_dim": 64,
                "parameters": f"omega_{j_idx + 1}=2*Delta_{j_idx + 1}={2.0 * deltas[j_idx]},C_{j_idx + 1}={int(cherns[j_idx])}",
                "numerical_value": f"{w_rec[j_idx]:.17g}",
                "reference_value": f"{w_exact[j_idx]:.17g}",
                "abs_error": f"{abs(w_rec[j_idx] - w_exact[j_idx]):.5e}",
            }
        )

    # ------------------------------------------------------------------------
    # 4(b): Invert 6x6 Fermi-Dirac kernel matrix F_{ma} = (1 + exp(beta (E_a - mu_m)))^{-1}
    #       across (-Delta_1, +Delta_1, -Delta_2, +Delta_2, -Delta_3, +Delta_3)
    # ------------------------------------------------------------------------
    band_energies = np.array(
        [-deltas[0], +deltas[0], -deltas[1], +deltas[1], -deltas[2], +deltas[2]],
        dtype=float,
    )
    band_cherns_exact = np.array([+1.0, -1.0, -2.0, +2.0, +1.0, -1.0], dtype=float)
    f_fermi = 1.0 / (1.0 + np.exp(beta * (band_energies[None, :] - mus_fermi[:, None])))
    cond_f = float(np.linalg.cond(f_fermi))
    sigma_mu_exact = f_fermi @ band_cherns_exact
    band_cherns_rec = np.linalg.solve(f_fermi, sigma_mu_vals)
    band_chern_max_err = float(np.max(np.abs(band_cherns_rec - band_cherns_exact)))

    assert np.max(np.abs(sigma_mu_vals - sigma_mu_exact)) < 1e-14
    assert band_chern_max_err < 1e-12, f"Test4b Fermi band Chern reconstruction error: {band_chern_max_err}"

    for mu_idx, mu_val in enumerate(mus_fermi):
        rows.append(
            {
                "test_group": "Test4b_Fermi_Measure_Inversion",
                "case_id": f"T4b_dc_hall_mu_{mu_val:+.1f}",
                "mesh_N": n_mesh,
                "matrix_dim": 64,
                "parameters": f"C_tot=0,beta=1,mu={mu_val:+.1f}",
                "numerical_value": f"{sigma_mu_vals[mu_idx]:.17g}",
                "reference_value": f"{sigma_mu_exact[mu_idx]:.17g}",
                "abs_error": f"{abs(sigma_mu_vals[mu_idx] - sigma_mu_exact[mu_idx]):.5e}",
            }
        )
    for a_idx, (e_val, c_true) in enumerate(zip(band_energies, band_cherns_exact)):
        rows.append(
            {
                "test_group": "Test4b_Fermi_Measure_Inversion",
                "case_id": f"T4b_reconstructed_band_Chern_a{a_idx + 1}_E_{e_val:+.1f}",
                "mesh_N": n_mesh,
                "matrix_dim": 64,
                "parameters": f"E_{a_idx + 1}={e_val:+.1f}",
                "numerical_value": f"{band_cherns_rec[a_idx]:.17g}",
                "reference_value": f"{c_true:.17g}",
                "abs_error": f"{abs(band_cherns_rec[a_idx] - c_true):.5e}",
            }
        )

    return {
        "mesh_N": n_mesh,
        "fock_hilbert_dim": 64,
        "layer_deltas": deltas.tolist(),
        "layer_cherns": cherns.tolist(),
        "total_lower_band_chern": float(cherns.sum()),
        "part_a_stieltjes_inversion": {
            "beta": beta,
            "mu": mu_stieltjes,
            "hbar_etas": etas.tolist(),
            "cauchy_matrix_condition_number": cond_m,
            "regulated_responses_numerical": k_reg_vals.tolist(),
            "regulated_responses_exact": k_reg_exact.tolist(),
            "transition_energies_2Delta": (2.0 * deltas).tolist(),
            "signed_transition_weights_reconstructed": w_rec.tolist(),
            "signed_transition_weights_exact": w_exact.tolist(),
            "max_abs_weight_error": w_max_err,
            "recovered_layer_cherns": c_layer_rec.tolist(),
            "max_abs_layer_chern_error": c_layer_max_err,
        },
        "part_b_fermi_inversion": {
            "beta": beta,
            "chemical_potentials_mu": mus_fermi.tolist(),
            "fermi_matrix_condition_number": cond_f,
            "dc_hall_responses_numerical": sigma_mu_vals.tolist(),
            "dc_hall_responses_exact": sigma_mu_exact.tolist(),
            "band_energies": band_energies.tolist(),
            "signed_band_cherns_reconstructed": band_cherns_rec.tolist(),
            "signed_band_cherns_exact": band_cherns_exact.tolist(),
            "max_abs_band_chern_error": band_chern_max_err,
        },
    }


def main() -> None:
    t_start = time.time()
    out_dir = Path(__file__).resolve().parent
    n_mesh = 64
    csv_rows: list[dict[str, Any]] = []

    t1 = run_test1(n_mesh, csv_rows)
    t2 = run_test2(n_mesh, csv_rows)
    t3 = run_test3(n_mesh, csv_rows)
    t4 = run_test4(n_mesh, csv_rows)
    elapsed = time.time() - t_start

    csv_path = out_dir / "structural_results.csv"
    fieldnames = [
        "test_group",
        "case_id",
        "mesh_N",
        "matrix_dim",
        "parameters",
        "numerical_value",
        "reference_value",
        "abs_error",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(csv_rows)

    summary = {
        "status": "ALL_TESTS_PASSED",
        "mesh_N": n_mesh,
        "elapsed_seconds": elapsed,
        "csv_row_count": len(csv_rows),
        "tolerances_verified": {
            "test1_covariant_ehresmann_residual_lt_1e-15": max(
                t1["fock_4state"]["covariant_residual_vs_true"],
                t1["fock_4state"]["rotated_W0k_covariant_residual"],
                t1["single_particle_2state"]["covariant_residual_vs_true"],
            ),
            "test1_naive_O1_error_magnitude_4state": abs(t1["fock_4state"]["naive_O1_error_vs_true"]),
            "test2_max_kubo_residual_lt_1e-15": max(p["kubo_fock_abs_error"] for p in t2["points"]),
            "test2_max_uhlmann_fft_curvature_error_lt_1e-14": max(
                max(
                    p["uhlmann_abelian_abs_error"],
                    p["uhlmann_nonabelian_band_abs_error"],
                    p["uhlmann_nonabelian_mean_abs_error"],
                )
                for p in t2["points"]
            ),
            "test2_max_plaquette_richardson_error_lt_1e-6": max(
                p["uhlmann_plaquette_holonomy_richardson_mean_err"] for p in t2["points"]
            ),
            "test3a_max_detuning_Y_error_lt_1e-15": max(p["abs_error_vs_Y"] for p in t3["part_a_detuning"]),
            "test3b_mu0_stack_coincidence_error_lt_1e-15": t3["part_b_stack_separation"][0]["abs_difference_sysA_minus_sysB"],
            "test3b_mu1p2_stack_separation": t3["part_b_stack_separation"][2]["abs_difference_sysA_minus_sysB"],
            "test3c_max_streda_fd8_error_lt_1e-12": max(
                max(p["streda_fd8_abs_error"] for p in t3["part_a_detuning"]),
                max(p["sysB_streda_fd8_abs_error"] for p in t3["part_b_stack_separation"]),
                t3["part_c_dispersive_streda_check"]["fd8_abs_error"],
            ),
            "test4a_stieltjes_weight_max_error_lt_1e-13": t4["part_a_stieltjes_inversion"]["max_abs_weight_error"],
            "test4b_fermi_band_chern_max_error_lt_1e-12": t4["part_b_fermi_inversion"]["max_abs_band_chern_error"],
        },
        "test1_ehresmann_2jet": t1,
        "test2_uhlmann_vs_kubo": t2,
        "test3_detuning_stack_streda": t3,
        "test4_measure_reconstruction": t4,
    }

    json_path = out_dir / "structural_summary.json"
    with json_path.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print(f"[PASS] All 4 structural verification suites passed on {n_mesh}x{n_mesh} mesh in {elapsed:.2f}s.")
    print(f"  -> Wrote {csv_path} ({len(csv_rows)} rows)")
    print(f"  -> Wrote {json_path}")
    for k, v in summary["tolerances_verified"].items():
        print(f"  * {k}: {v:.6e}")


if __name__ == "__main__":
    main()
