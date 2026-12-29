# Battery Data Pipeline: From .mat to SQL

The MIT battery data is great, but it's a pain to work with. It comes in 3 .mat files, nested, with 140 cells inside. You can't query it, you can't filter it, you have to parse it every time.

So I built a pipeline to fix that.

## Data

Severson et al., 2019: LFP / graphite cells, cycled to 80% SOH. MIT / Stanford / Toyota Research Institute.

Download the 3 .mat files from https://data.matr.io/1/projects/5c48dd2bc625d700019f3204 and put them in ../data/ (a data folder next to this repo folder):

- `2017-05-12_batchdata_updated_struct_errorcorrect.mat`
- `2017-06-30_batchdata_updated_struct_errorcorrect.mat`
- `2018-04-12_batchdata_updated_struct_errorcorrect.mat`

The raw files contain 140 cells (46 + 48 + 46). The paper reports 124 cells after cleaning. This DB keeps all 140, including 2 cells with NULL cycle_life.

## What I did

Simple ETL in Python + SQL:

- **Extract**: Read the 3 .mat files with h5py
- **Transform**: Unnested the MATLAB structures, cleaned barcodes, extracted capacity and cycle life
- **Load**: Loaded everything into SQLite (`battery.db`, 2.7 MB, generated locally, not committed)

| Table | Rows | What it holds |
| --- | --- | --- |
| cells | 140 | One row per cell: batch, cell_index, cycle_life, charge_policy, barcode |
| cycles | 114,738 | One row per cycle: discharge_capacity, charge_capacity, coulombic_efficiency |

Then 5 queries for the stuff I actually check:

1. Average capacity at cycle 10, 100, 500 per batch
2. Top 10 cells with biggest loss 10 to 100
3. ΔQ 100-10 in SQL, same feature as in the paper
4. Cells in Batch 2 with >20% loss
5. Degradation curve every 50 cycles

## Result

Same ΔQ feature from the paper, but now calculated directly in SQL. No more re-parsing .mat files. If I want to check degradation, I just query the DB.

## Files

| File | What it does |
| --- | --- |
| build_db.py | Parses .mat files in `../data/` and builds battery.db |
| schema.sql | Creates cells and cycles |
| queries.sql | The 5 queries |
| predict_baseline.py | Baseline model on top of the DB |
| predict_log_model.py | Log model, better fit for early-life prediction |

## How to run

```bash
pip install h5py numpy
python build_db.py
sqlite3 battery.db < queries.sql
python predict_baseline.py
python predict_log_model.py
