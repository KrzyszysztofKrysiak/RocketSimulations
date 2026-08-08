"""
FILE: plotting.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.0

DESCRIPTION:
Utility module for generating standardized engineering plots and visualizations.
Uses a customized matplotlib style for a professional research aesthetic.

DEPENDENCIES:
matplotlib
numpy
"""

import matplotlib.pyplot as plt
import numpy as np

# ═════════════════════════════════════════════════════════════════
#  DYNAMICAL STYLING
# ═════════════════════════════════════════════════════════════════

def apply_styling():
    """
    FUNCTION: apply_styling

    PURPOSE:
    Configures matplotlib defaults for a modern engineering report look.
    """
    plt.style.use('dark_background')
    plt.rcParams.update({
        'font.family': 'monospace',
        'axes.grid': True,
        'grid.alpha': 0.2,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'lines.linewidth': 2.0,
        'font.size': 10
    })


def plot_simulation_summary(time, thrust, pressure, title=""):
    """
    FUNCTION: plot_simulation_summary

    PURPOSE:
    Creates a standard two-pane plot (Thrust and Pressure).

    PARAMETERS:
    time     — [array] time domain [s]
    thrust   — [array] thrust history [N]
    pressure — [array] chamber pressure [bar]
    title    — [str] main plot title

    RETURNS:
    fig, ax  — Figure and axis objects
    """
    apply_styling()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)
    
    # Thrust curve
    ax1.plot(time, thrust, color='#00FFFF', label='Thrust [N]')
    ax1.fill_between(time, 0, thrust, alpha=0.1, color='#00FFFF')
    ax1.set_ylabel('Ciąg [N]')
    ax1.legend()
    
    # Pc curve
    ax2.plot(time, pressure, color='#FF8C00', label='Chamber Pressure [bar]')
    ax2.set_ylabel('Pc [bar]')
    ax2.set_xlabel('Czas [s]')
    ax2.legend()
    
    if title:
        fig.suptitle(title, fontsize=14, fontweight='bold', color='#00FFFF')
        
    fig.tight_layout()
    return fig, (ax1, ax2)


if __name__ == "__main__":
    apply_styling()
    t = np.linspace(0, 10, 100)
    f = 1000 * np.sin(t/3)
    p = 50 * np.sin(t/3)
    
    fig, _ = plot_simulation_summary(t, f, p, "TEST STAND PLOT")
    plt.show()
