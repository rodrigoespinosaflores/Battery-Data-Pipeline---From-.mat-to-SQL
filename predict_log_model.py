import sqlite3
import numpy as np

c = sqlite3.connect('battery.db')

rows = c.execute("""
    SELECT cells.cell_id, cells.cycle_life,
    (SELECT discharge_capacity FROM cycles WHERE cell_id=cells.cell_id AND cycle=10) as q10,
    (SELECT discharge_capacity FROM cycles WHERE cell_id=cells.cell_id AND cycle=50) as q50,
    (SELECT discharge_capacity FROM cycles WHERE cell_id=cells.cell_id AND cycle=100) as q100
    FROM cells WHERE cycle_life IS NOT NULL
""").fetchall()

data = []
for cell_id, life, q10, q50, q100 in rows:
    if q10 and q50 and q100:
        # Features: loss 10->50, loss 50->100, final capacity
        f1 = q10 - q50
        f2 = q50 - q100
        f3 = q100
        data.append((f1, f2, f3, np.log(life), life, cell_id))

X = np.array([[d[0], d[1], d[2]] for d in data])
y_log = np.array([d[3] for d in data])
y = np.array([d[4] for d in data])

# Linear regression for log(life)
A = np.hstack([X, np.ones((len(X), 1))])
coef, *_ = np.linalg.lstsq(A, y_log, rcond=None)
pred_log = A @ coef
pred = np.exp(pred_log)

corr = np.corrcoef(pred, y)[0, 1]
print(f"Correlation prediction vs real (with log): {corr:.3f}")
print(f"Coefs: {coef}")

for cell_id in [1, 48]:
    idx = [d[5] for d in data].index(cell_id)
    print(f"Cell {cell_id}: predicts {pred[idx]:.0f} cycles, real {y[idx]:.0f} cycles")