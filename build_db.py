import os
import sqlite3
import h5py
import numpy as np

DB_PATH = "battery.db"
DATA_DIR = "../data"

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

with open("schema.sql") as f:
    cur.executescript(f.read())

def read_ref(hf, dataset, i):
    ref = dataset[i, 0]
    obj = hf[ref]
    try:
        return obj[()]
    except:
        return obj

def read_str(hf, dataset, i):
    # For charge_policy and barcode which are strings
    try:
        val = read_ref(hf, dataset, i)
        if isinstance(val, np.ndarray):
            # Decode if it comes as array of chars
            return "".join(chr(c) for c in val.flatten() if c != 0)
        return str(val)
    except:
        return ""

for fname in sorted(os.listdir(DATA_DIR)):
    if not fname.endswith(".mat"):
        continue
    print(f"Loading {fname}...", flush=True)
    path = os.path.join(DATA_DIR, fname)
    with h5py.File(path, 'r') as hf:
        batch = hf['batch']
        n = batch['cycle_life'].shape[0]
        print(f" {n} cells in this batch", flush=True)

        for i in range(n):
            try:
                cl = read_ref(hf, batch['cycle_life'], i)
                cycle_life = int(np.array(cl).flatten()[0])
            except:
                cycle_life = None

            # Now we save charge_policy and barcode
            charge_policy = read_str(hf, batch['charge_policy'], i) if 'charge_policy' in batch else ""
            barcode = read_str(hf, batch['barcode'], i) if 'barcode' in batch else ""

            cur.execute(
                "INSERT INTO cells (batch, cell_index, cycle_life, charge_policy, barcode) VALUES (?,?,?,?,?)",
                (fname, i, cycle_life, charge_policy, barcode)
            )
            cell_id = cur.lastrowid

            try:
                summary_ref = batch['summary'][i, 0]
                summary = hf[summary_ref]
                qd = np.array(summary['QDischarge'][()]).flatten()
                if i < 2 and len(qd) > 10:
                    print(f" cell {i}: {len(qd)} cycles, Qd[10]={qd[10]:.3f}", end="")
                # executemany = faster and more professional
                rows = [(cell_id, cyc+1, float(q)) for cyc, q in enumerate(qd) if np.isfinite(q)]
                cur.executemany(
                    "INSERT INTO cycles (cell_id, cycle, discharge_capacity) VALUES (?,?,?)",
                    rows
                )
            except Exception as e:
                print(f" Warning cell {i}: {e}")

    conn.commit()
    print(f" Done {fname}", flush=True)

conn.close()
print("Done. battery.db created")
