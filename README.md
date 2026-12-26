# Battery-Data-Pipeline---From-.mat-to-SQL

The MIT battery data is great, but it's a pain to work with.
It comes in 3 .mat files, nested, with 124 LFP cells inside. You can't query it, you can't filter it, you have to parse it every time.
So I built a pipeline to fix that.

## Data

Severson et al., 2019 - 124 LFP / graphite cells, cycled to 80% SOH.
MIT / Stanford / Toyota Research Institute.

## What I did

Simple ETL in Python + SQL:

• Extract: Read the 3 .mat files with h5py<br>
• Transform: Unnested the MATLAB structures, cleaned barcodes, extracted capacity, voltage, cycle life<br>
• Load: Loaded everything into SQLite

| Table | Rows | What it holds |
| --- | --- | --- |
| cells | 124 | One row per cell, batch, charge policy, cycle life |
| cycles | 114,738 | One row per cycle, capacity, voltage, current |

Then 5 queries for the stuff I actually check:

1. Average capacity at cycle 10, 100, 500 per batch
2. Top 10 cells with biggest loss 10 -> 100
3. ΔQ 100-10 in SQL, same feature as in the paper
4. Cells in Batch 2 with >20% loss
5. Degradation curve every 50 cycles

## Result

Same ΔQ feature from the paper, but now calculated directly in SQL.<br>
No more re-parsing .mat files. If I want to check degradation, I just query the DB.

## Files

| Files | What it does | 
| --- | --- | 
| build_db.py | Parses .mat and builds battery.db | 
| schema.sql | Creates cells and cycles | 
| queries.sql | The 5 queries | 
| predict_baseline.py | Baseline model on top of the DB | 
| predict_log_model.py | Log model, better fit for early-life prediction |

## How to run

pip install -r requirements.txt<br>
python build_db.py<br>
