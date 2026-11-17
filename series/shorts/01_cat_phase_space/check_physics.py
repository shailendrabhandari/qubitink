"""Check cat_reel.wigner against a full master-equation solution (QuTiP).   pip install qutip
The solution depends only on the rotation angle w*t and the accumulated loss G = integral of kappa,
so each test time is compared with a constant-kappa run that has the same w*t and G."""
import numpy as np
import qutip as qt
from cat_reel import ALPHA, OMEGA, XMAX, G_of, negativity, wigner

N = 70
x = np.linspace(-XMAX, XMAX, 161)
X, P = np.meshgrid(x, x)
a = qt.destroy(N)
psi0 = (qt.coherent(N, ALPHA) + qt.coherent(N, -ALPHA)).unit()
for t in (0.0, 15.0, 55.0, 70.0, 100.0):
    G = G_of(t)
    kappa = G / t if t > 0 else 0.0
    rho = qt.mesolve(OMEGA * a.dag() * a, psi0, [0, t], c_ops=[np.sqrt(kappa) * a] if kappa else [],
                     options={"store_states": True, "nsteps": 200000}).states[-1] if t > 0 else psi0
    err = np.max(np.abs(qt.wigner(rho, x, x) - wigner(t, (X + 1j * P) / np.sqrt(2))))
    print(f"t={t:5.1f} s  G={G:.3f}  max|W - W_qutip|={err:.1e}  negativity={negativity(t):.4f}")
