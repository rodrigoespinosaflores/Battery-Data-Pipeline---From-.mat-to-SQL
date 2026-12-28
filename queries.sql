-- Battery SQL - 3 Batches LFP
-- Queries on battery.db

-- Q1: Average capacity per batch at cycle 10, 100, 500
SELECT c.batch, cy.cycle, AVG(cy.discharge_capacity) AS avg_capacity_Ah
FROM cells c
JOIN cycles cy ON c.cell_id = cy.cell_id
WHERE cy.cycle IN (10, 100, 500)
GROUP BY c.batch, cy.cycle
ORDER BY c.batch, cy.cycle;

-- Q2: Top 10 worst cells - largest loss between cycle 10 and 100
WITH q10 AS (
  SELECT cell_id, discharge_capacity AS cap10 FROM cycles WHERE cycle = 10
),
q100 AS (
  SELECT cell_id, discharge_capacity AS cap100 FROM cycles WHERE cycle = 100
)
SELECT q10.cell_id, q10.cap10, q100.cap100,
       (q100.cap100 - q10.cap10) AS delta_q_100_10,
       (q100.cap100 - q10.cap10) / q10.cap10 * 100 AS pct_loss
FROM q10 JOIN q100 ON q10.cell_id = q100.cell_id
ORDER BY pct_loss ASC
LIMIT 10;

-- Q3: Delta Q 100-10 per cell - key metric from battery-life-prediction Repo, now in SQL
SELECT cell_id,
       MAX(CASE WHEN cycle = 100 THEN discharge_capacity END) -
       MAX(CASE WHEN cycle = 10 THEN discharge_capacity END) AS delta_q_100_10
FROM cycles
WHERE cycle IN (10, 100)
GROUP BY cell_id;

-- Q4: Average cycle life per batch
SELECT batch,
       COUNT(*) AS n_cells,
       AVG(cycle_life) AS avg_cycle_life,
       MIN(cycle_life) AS min_cycle_life,
       MAX(cycle_life) AS max_cycle_life
FROM cells
WHERE cycle_life IS NOT NULL
GROUP BY batch
ORDER BY avg_cycle_life DESC;

-- Q5: Degradation curve - average capacity every 50 cycles
SELECT (cycle / 50) * 50 AS cycle_bin,
       AVG(discharge_capacity) AS avg_capacity_Ah
FROM cycles
GROUP BY cycle_bin
ORDER BY cycle_bin;