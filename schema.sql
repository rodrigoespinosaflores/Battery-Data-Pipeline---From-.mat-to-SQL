-- Schema for battery.db - 3 Batches LFP
-- Cells table: metadata per cell
-- Cycles table: capacity per cycle

CREATE TABLE IF NOT EXISTS cells (
    cell_id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch TEXT,
    cell_index INTEGER,
    cycle_life INTEGER,
    charge_policy TEXT,
    barcode TEXT
);

CREATE TABLE IF NOT EXISTS cycles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cell_id INTEGER,
    cycle INTEGER,
    discharge_capacity REAL,
    charge_capacity REAL,
    coulombic_efficiency REAL,
    FOREIGN KEY(cell_id) REFERENCES cells(cell_id)
);