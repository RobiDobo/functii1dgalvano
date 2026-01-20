import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# --- 1. Parametrii Inițiali ---
T_init = 1.0      # s [cite: 169]
tau_init = 0.1    # s [cite: 169]
H_init = 10.0     # mm [cite: 169]
v_init = 50.0     # mm/s

def get_scan_physics_parabolic(t_raw, T, tau, H, v):
    """Implementare Tabelul 1, coloana (p) - Liniar + Parabolic [cite: 173]"""
    t = t_raw % T
    
    # Interval 1: (0, tau)
    if 0 <= t < tau:
        x = -(v * t**2) / (2 * tau) + H
        dx = -(v * t) / tau
        ddx = -v / tau
    # Interval 2: (tau, T/2 - tau)
    elif tau <= t < (T/2 - tau):
        x = -v * (t - T/4)
        dx = -v
        ddx = 0
    # Interval 3: [T/2 - tau, T/2 + tau]
    elif (T/2 - tau) <= t < (T/2 + tau):
        x = (v * t**2) / (2 * tau) - (v * T * t) / (2 * tau) - H + (v * T**2) / (8 * tau)
        dx = (v * t) / tau - (v * T) / (2 * tau)
        ddx = v / tau
    # Interval 4: [T/2 + tau, T - tau]
    elif (T/2 + tau) <= t < (T - tau):
        x = v * (t - 3*T/4)
        dx = v
        ddx = 0
    # Interval 5: [T - tau, T]
    else:
        x = -(v * t**2) / (2 * tau) + (v * T * t) / tau + H - (v * T**2) / (8 * tau)
        dx = -(v * t) / tau + (v * T) / tau
        ddx = -v / tau
    return x, dx, ddx

# --- 2. Interfață Grafică ---
fig, axs = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
plt.subplots_adjust(left=0.1, bottom=0.35, right=0.75, hspace=0.25)

t_vals = np.linspace(0, 2*T_init, 3000)
x, vx, ax = np.vectorize(get_scan_physics_parabolic)(t_vals, T_init, tau_init, H_init, v_init)

line_x, = axs[0].plot(t_vals, x, 'b', label='Poziție x(t)')
line_vx, = axs[1].plot(t_vals, vx, 'g', label='Viteză v_x(t)')
line_ax, = axs[2].plot(t_vals, ax, 'm', label='Accelerație a_x(t)')

# Etichete axe cu unități 
axs[0].set_ylabel('x (mm)')
axs[1].set_ylabel('v_x (mm/s)')
axs[2].set_ylabel('a_x (mm/s²)')
axs[2].set_xlabel('Timp t (s)')

for ax in axs:
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')

# Caseta de text pentru Indicatorii de Performanță (Tabel 2)
perf_text = fig.text(0.78, 0.5, '', fontsize=10, bbox=dict(facecolor='white', alpha=0.5))

def update_perf_metrics(v, H, tau, T):
    """Calculează metricile din Tabelul 2 pentru profilul parabolic """
    # r = xa / H. Din Eq (24) => xa = H - (v*tau)/2
    xa = H - (v * tau) / 2
    r = xa / H
    
    # Eq (9): Duty cycle parabolic 
    eta_p = 1 - (4 * tau) / T
    
    # Eq (11): Max inertia torque 
    ax_max = v / tau
    
    text = (
            f"------------------\n"
            f"Ratio r (xa/H): {r:.3f}\n"
            f"Duty cycle η: {eta_p*100:.1f}")
    perf_text.set_text(text)

# Slidere
ax_color = 'lightgoldenrodyellow'
s_v = Slider(plt.axes([0.15, 0.25, 0.55, 0.03], facecolor=ax_color), 'v (mm/s)', 10, 250, v_init)
s_H = Slider(plt.axes([0.15, 0.20, 0.55, 0.03], facecolor=ax_color), 'H (mm)', 5, 50, H_init)
s_tau = Slider(plt.axes([0.15, 0.15, 0.55, 0.03], facecolor=ax_color), 'tau (s)', 0.01, 0.25, tau_init)
s_T = Slider(plt.axes([0.15, 0.10, 0.55, 0.03], facecolor=ax_color), 'T (s)', 0.5, 3.0, T_init)

v_lines = []
def draw_intervals(T, tau):
    global v_lines
    for line in v_lines: line.remove()
    v_lines = []
    puncte = [0, tau, T/2 - tau, T/2, T/2 + tau, T - tau, T]
    for ax in axs:
        for p_idx in range(2):
            offset = p_idx * T
            for val in puncte:
                l = ax.axvline(x=val + offset, color='gray', linestyle='--', alpha=0.4)
                v_lines.append(l)

def update(val):
    v, H, tau, T = s_v.val, s_H.val, s_tau.val, s_T.val
    
    # Protecție: timpul de revenire nu poate depăși un sfert de perioadă
    if tau > T/4: tau = T/4
    
    new_t = np.linspace(0, 2*T, 3000)
    x_n, vx_n, ax_n = np.vectorize(get_scan_physics_parabolic)(new_t, T, tau, H, v)
    
    line_x.set_data(new_t, x_n)
    line_vx.set_data(new_t, vx_n)
    line_ax.set_data(new_t, ax_n)
    
    for ax in axs: ax.set_xlim(0, 2*T)
    axs[0].set_ylim(min(x_n)*1.1 - 2, max(x_n)*1.1 + 2)
    axs[1].set_ylim(min(vx_n)*1.1 - 10, max(vx_n)*1.1 + 10)
    axs[2].set_ylim(min(ax_n)*1.2 - 20, max(ax_n)*1.2 + 20)
    
    draw_intervals(T, tau)
    update_perf_metrics(v, H, tau, T)
    fig.canvas.draw_idle()

for s in [s_v, s_H, s_tau, s_T]: s.on_changed(update)
draw_intervals(T_init, tau_init)
update_perf_metrics(v_init, H_init, tau_init, T_init)
plt.show()