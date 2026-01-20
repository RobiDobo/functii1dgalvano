import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# --- 1. Parametrii Inițiali ---
L_init = 2500.0   # mm
T_init = 1.0      # s
tau_init = 0.1    # s
H_init = 10.0     # mm
v_init = 50.0     # mm/s

def get_scan_physics_sinusoidal(t_raw, T, tau, H, v):
    """Implementare Liniar + Sinusoidal conform Tabelului 1 (s)"""
    t = t_raw % T
    
    # Calculăm automat xa pentru a asigura continuitatea (matching)
    xa = v * (T/4 - tau)
    # Protecție pentru xa < H (matematic cosinusul nu poate depăși amplitudinea H)
    xa = max(-H * 0.99, min(xa, H * 0.99))
    
    # Pulsația omega conform Tabelului 1
    omega = v / np.sqrt(H**2 - xa**2)
    
    # Interval 1: (0, tau)
    if 0 <= t < tau:
        x = H * np.cos(omega * t)
        dx = -H * omega * np.sin(omega * t)
        ddx = -H * (omega**2) * np.cos(omega * t)
    # Interval 2: (tau, T/2 - tau)
    elif tau <= t < (T/2 - tau):
        x = -v * (t - T/4)
        dx = -v
        ddx = 0
    # Interval 3: [T/2 - tau, T/2 + tau]
    elif (T/2 - tau) <= t < (T/2 + tau):
        x = -H * np.cos(omega * (t - T/2))
        dx = H * omega * np.sin(omega * (t - T/2))
        ddx = H * (omega**2) * np.cos(omega * (t - T/2))
    # Interval 4: [T/2 + tau, T - tau]
    elif (T/2 + tau) <= t < (T - tau):
        x = v * (t - 3*T/4)
        dx = v
        ddx = 0
    # Interval 5: [T - tau, T]
    else:
        x = H * np.cos(omega * (T - t))
        dx = H * omega * np.sin(omega * (T - t))
        ddx = -H * (omega**2) * np.cos(omega * (T - t))
        
    return x, dx, ddx

# --- 2. Configurare Vizualizare ---
fig, axs = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
plt.subplots_adjust(left=0.15, bottom=0.35, hspace=0.25)

t_vals = np.linspace(0, 2*T_init, 3000)
x, dx, ddx = np.vectorize(get_scan_physics_sinusoidal)(t_vals, T_init, tau_init, H_init, v_init)

# Calcul mărimi unghiulare conform ecuațiilor (2)
theta = 0.5 * np.arctan(x / L_init)
theta_dot = (dx / (2 * L_init)) / (1 + (x / L_init)**2)
theta_ddot = (1 / (2 * L_init)) * (ddx / (1 + (x / L_init)**2)) - (x * dx**2 / L_init**3) / (1 + (x / L_init)**2)**2

line_theta, = axs[0].plot(t_vals, theta, color='blue', label='theta(t) - Sinusoidal')
line_vtheta, = axs[1].plot(t_vals, theta_dot, color='green', label='theta_dot(t)')
line_atheta, = axs[2].plot(t_vals, theta_ddot, color='magenta', label='theta_ddot(t)')

# Etichete axe cu unități
axs[0].set_ylabel('Unghi theta (rad)')
axs[1].set_ylabel('Viteză ungh. (rad/s)')
axs[2].set_ylabel('Accelerație ungh. (rad/s²)')
axs[2].set_xlabel('Timp t (s)')

for ax in axs:
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')

# --- 3. Creare Slidere cu Unități ---
ax_color = 'lightgoldenrodyellow'
s_v   = Slider(plt.axes([0.2, 0.25, 0.65, 0.03], facecolor=ax_color), 'v (mm/s)', 10.0, 200.0, valinit=v_init)
s_H   = Slider(plt.axes([0.2, 0.20, 0.65, 0.03], facecolor=ax_color), 'H (mm)', 1.0, 50.0, valinit=H_init)
s_tau = Slider(plt.axes([0.2, 0.15, 0.65, 0.03], facecolor=ax_color), 'tau (s)', 0.01, 0.2, valinit=tau_init)
s_T   = Slider(plt.axes([0.2, 0.10, 0.65, 0.03], facecolor=ax_color), 'T (s)', 0.5, 3.0, valinit=T_init)
s_L   = Slider(plt.axes([0.2, 0.05, 0.65, 0.03], facecolor=ax_color), 'L (mm)', 100.0, 5000.0, valinit=L_init)

def update(val):
    v, H, tau, T, L = s_v.val, s_H.val, s_tau.val, s_T.val, s_L.val
    
    new_t = np.linspace(0, 2*T, 3000)
    x_new, dx_new, ddx_new = np.vectorize(get_scan_physics_sinusoidal)(new_t, T, tau, H, v)
    
    # Recalculare unghiulară folosind noile date
    theta_new = 0.5 * np.arctan(x_new / L)
    td_new = (dx_new / (2 * L)) / (1 + (x_new / L)**2)
    tdd_new = (1 / (2 * L)) * (ddx_new / (1 + (x_new / L)**2)) - (x_new * dx_new**2 / L**3) / (1 + (x_new / L)**2)**2
    
    line_theta.set_data(new_t, theta_new)
    line_vtheta.set_data(new_t, td_new)
    line_atheta.set_data(new_t, tdd_new)
    
    for ax in axs:
        ax.set_xlim(0, 2*T)
    
    # Ajustare scale Y pentru a păstra curbele vizibile
    axs[0].set_ylim(min(theta_new)*1.2, max(theta_new)*1.2)
    axs[1].set_ylim(min(td_new)*1.2, max(td_new)*1.2)
    axs[2].set_ylim(min(tdd_new)*1.2, max(tdd_new)*1.2)
    
    fig.canvas.draw_idle()

for s in [s_v, s_H, s_tau, s_T, s_L]:
    s.on_changed(update)

plt.show()