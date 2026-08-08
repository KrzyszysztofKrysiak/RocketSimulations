import sys
import os
import json
import matplotlib.pyplot as plt

# Ensure project root is in path
sys.path.insert(0, '.')
from core.engine_model import EngineModel

# Run simulation for current profile
em = EngineModel.from_profile('orzel7')
report = em.simulate()

# Extract data
times = [p.time_s for p in report.curve]
thrust = [p.thrust_n for p in report.curve]
of = [p.of_ratio for p in report.curve]

# Plot Thrust vs Time
plt.figure(figsize=(8,4))
plt.plot(times, thrust, label='Thrust (N)', color='#ff6600')
plt.title('Thrust vs Time')
plt.xlabel('Time (s)')
plt.ylabel('Thrust (N)')
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig('thrust_vs_time.png')
plt.close()

# Plot O/F vs Time
plt.figure(figsize=(8,4))
plt.plot(times, of, label='O/F', color='#0066ff')
plt.title('O/F Ratio vs Time')
plt.xlabel('Time (s)')
plt.ylabel('O/F')
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig('of_vs_time.png')
plt.close()

print('Plots saved: thrust_vs_time.png, of_vs_time.png')
