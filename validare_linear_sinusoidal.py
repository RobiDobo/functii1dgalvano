import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# --- 1. Parametrii Inițiali ---
L_init = 2500.0   # mm
T_init = 1.0      # s
tau_init = 0.1    # s
H_init = 10.0     # mm
v_init = 50.0     # mm/s
xa_init = 7.0     # mm

def scan_sinusoidal(t_raw, T, tau, H, v, xa):
    """Implementare strictă a Tabelului 1, coloana (s)"""
    t = t_raw % T
    # Evităm eroarea sqrt(negativ) dacă xa > H
    valid_xa = min(xa, H * 0.999)
    numitor = np.sqrt(H**2 - valid_xa**2)
    k = v / numitor
    
    if 0 <= t < tau:
        x = H * np.cos(k * t)
        dx = -H * k * np.sin(k * t)
        ddx = -H * (k**2) * np.cos(k * t)
    elif tau <= t < (T/2 - tau):
        x = -v * (t - T/4)
        dx = -v
        ddx = 0
    elif (T/2 - tau) <= t < (T/2 + tau):
        x = -H * np.cos(k * (t - T/2))
        dx = H * k * np.sin(k * (t - T/2))
        ddx = H * (k**2) * np.cos(k * (t - T/2))
    elif (T/2 + tau) <= t < (T - tau):
        x = v * (t - 3*T/4)
        dx = v
        ddx = 0
    else:
        x = H * np.cos(k * (T - t))
        dx = H * k * np.sin(k * (T - t))
        ddx = -H * (k**2) * np.cos(k * (T - t))
    return x, dx, ddx

# --- 2. Inițializare Grafic ---
fig, axs = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
plt.subplots_adjust(bottom=0.35, hspace=0.15)

t_vals = np.linspace(0, 2*T_init, 2000)
x, dx, ddx = np.vectorize(scan_sinusoidal)(t_vals, T_init, tau_init, H_init, v_init, xa_init)

line_x, = axs[0].plot(t_vals, x, color='blue', label='x(t)- liniar+sinusoidal')
line_vx, = axs[1].plot(t_vals, dx, color='green', label='v_x(t)')
line_ax, = axs[2].plot(t_vals, ddx, color='magenta', label='a_x(t)')

# Setări axe
for ax, lbl in zip(axs, ['Poziție (mm)', 'Viteză (mm/s)', 'Accelerație (mm/s²)']):
    ax.set_ylabel(lbl)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')


# Caseta de text pentru Indicatorii de Performanță (Tabel 2)
perf_text = fig.text(0.78, 0.9, '', fontsize=10, bbox=dict(facecolor='white', alpha=0.5))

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


# --- 3. Creare Slidere ---
ax_color = 'lightgoldenrodyellow'
s_v = Slider(plt.axes([0.15, 0.25, 0.7, 0.03], facecolor=ax_color), 'v [mm/s]', 10.0, 200.0, valinit=v_init)
s_xa = Slider(plt.axes([0.15, 0.20, 0.7, 0.03], facecolor=ax_color), 'x_a [mm]', 1.0, 15.0, valinit=xa_init)
s_H = Slider(plt.axes([0.15, 0.15, 0.7, 0.03], facecolor=ax_color), 'H [mm]', 5.0, 30.0, valinit=H_init)
s_tau = Slider(plt.axes([0.15, 0.10, 0.7, 0.03], facecolor=ax_color), 'tau [s]', 0.01, 0.2, valinit=tau_init)
s_T = Slider(plt.axes([0.15, 0.05, 0.7, 0.03], facecolor=ax_color), 'T [s]', 0.5, 3.0, valinit=T_init)

def update(val):
    v = s_v.val
    xa = s_xa.val
    H = s_H.val
    tau = s_tau.val
    T = s_T.val
    
    # Recalculare date
    new_t = np.linspace(0, 2*T, 2000)
    x_new, dx_new, ddx_new = np.vectorize(scan_sinusoidal)(new_t, T, tau, H, v, xa)
    
    # Update linii
    line_x.set_data(new_t, x_new)
    line_vx.set_data(new_t, dx_new)
    line_ax.set_data(new_t, ddx_new)
    
    # Update limite axe X
    for ax in axs:
        ax.set_xlim(0, 2*T)
    
    # Ajustare automată limite Y pentru a vedea "săriturile"
    axs[0].set_ylim(min(x_new)*1.1, max(x_new)*1.1)
    axs[1].set_ylim(min(dx_new)*1.1, max(dx_new)*1.1)
    axs[2].set_ylim(min(ddx_new)*1.1, max(ddx_new)*1.1)
    draw_intervals(T, tau)
    update_perf_metrics(v, H, tau, T)
    fig.canvas.draw_idle()

# Înregistrare evenimente
for s in [s_v, s_xa, s_H, s_tau, s_T]:
    s.on_changed(update)


# Obiecte pentru liniile verticale și text (pentru a le putea șterge/reface)
v_lines = []
v_texts = []

def draw_intervals(T, tau):
    """Desenează liniile de demarcație conform Tabelului 1"""
    global v_lines, v_texts
    # Curățăm liniile vechi
    for line in v_lines: line.remove()
    for text in v_texts: text.remove()
    v_lines = []
    v_texts = []
    
    puncte = [0, tau, T/2 - tau, T/2, T/2 + tau, T - tau, T]
    etichete = ['0', r'$\tau$', r'$\frac{T}{2}-\tau$', r'$\frac{T}{2}$', r'$\frac{T}{2}+\tau$', r'$T-\tau$', r'$T$']
    
    for ax in axs:
        for p_idx in range(2): # 2 perioade
            offset = p_idx * T
            for val, txt in zip(puncte, etichete):
                l = ax.axvline(x=val + offset, color='gray', linestyle='--', alpha=0.5, linewidth=1)
                v_lines.append(l)
                if ax == axs[2] and p_idx == 0:
                    t = ax.text(val, ax.get_ylim()[0], txt, ha='center', va='bottom', fontsize=9)
                    v_texts.append(t)

draw_intervals(T_init, tau_init)
update_perf_metrics(v_init, H_init, tau_init, T_init)

plt.show()