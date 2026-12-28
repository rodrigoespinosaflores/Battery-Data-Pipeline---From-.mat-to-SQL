import sqlite3
import numpy as np

c = sqlite3.connect('battery.db')

# 1. Get for each cell: capacity at cycle 10, at cycle 100, and its real life
rows = c.execute("""
    SELECT cells.cell_id, cells.cycle_life,
    (SELECT discharge_capacity FROM cycles WHERE cell_id=cells.cell_id AND cycle=10) as q10,
    (SELECT discharge_capacity FROM cycles WHERE cell_id=cells.cell_id AND cycle=100) as q100
    FROM cells WHERE cycle_life IS NOT NULL
""").fetchall()

# 2. Feature: how much it lost in 100 cycles
# If it loses a lot -> it should live less
data = []
for cell_id, life, q10, q100 in rows:
    if q10 and q100:
        loss = q10 - q100  # delta Q
        data.append((loss, life))

loss = np.array([d[0] for d in data])
life = np.array([d[1] for d in data])

# 3. Simple linear regression: life = a * loss + b
A = np.vstack([loss, np.ones(len(loss))]).T
a, b = np.linalg.lstsq(A, life, rcond=None)[0]
print(f"Average loss in 100 cycles: {loss.mean():.4f} Ah")
print(f"Equation: life = {a:.1f} * loss + {b:.1f}")

# 4. How well does it predict? Correlation
corr = np.corrcoef(loss, life)[0, 1]
print(f"Correlation loss vs life: {corr:.3f}")

# 5. Example: cell 1 and cell 48
for cell_id in [1, 48]:
    q10 = c.execute("SELECT discharge_capacity FROM cycles WHERE cell_id=? AND cycle=10", (cell_id,)).fetchone()[0]
    q100 = c.execute("SELECT discharge_capacity FROM cycles WHERE cell_id=? AND cycle=100", (cell_id,)).fetchone()[0]
    p = q10 - q100
    pred = a * p + b
    real = c.execute("SELECT cycle_life FROM cells WHERE cell_id=?", (cell_id,)).fetchone()[0]
    print(f"Cell {cell_id}: lost {p:.4f} -> predicts {pred:.0f} cycles, real {real} cycles")