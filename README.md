# Brain changes across the lifespan: estimating age from MRI

How does brain volume change from young adulthood to late adulthood, and can a machine-learning model predict a participant's age from their brain scan? This project answers both questions with a reproducible analysis pipeline. It uses 563 publicly available brain MRI scans from three London hospitals. A non-technical version is in [README_PLAIN_LANGUAGE.md](README_PLAIN_LANGUAGE.md).

Status: the pre-registered analysis is complete (8 October 2026). H1 to H5 are supported, H6 is not supported, and H7 meets its rule but is uninformative. Terms are defined in [Terms and abbreviations](docs/methodology.md#terms-and-abbreviations). The analysis plan was pre-registered in [PREREGISTRATION.md](PREREGISTRATION.md) before any model was run (commit [063dc19](https://github.com/mgoldenitz/brain-ageing-pipeline/commit/063dc19), 5 October 2026).

## Key findings

Brain volume falls with age from 20 to 86. Grey matter falls by about 20 cm³ (3.5%) per decade. White matter peaks in the late 30s and then declines. Cerebrospinal fluid (CSF) rises about 2.2 times faster after age 60, with a fitted slope of +24.5 cm³ per decade after 60 compared with +11.1 before. The hippocampus, a structure involved in memory, is stable until about 60 and then loses about 8% per decade.

A machine-learning model estimates age from 18 brain volumes with a mean absolute error of 7.37 years (random forest, 531 scans). The mean-age baseline has an error of 14.31 years. Error on a hospital the model had not been trained on was not higher overall, so H6 is not supported. Per-site values are in [docs/methodology.md](docs/methodology.md#brain-age-model-h5-h6).

In 1,000 simulated samples of 25 participants, the hippocampus-age effect was detected in 21% of samples. Where it was detected, its size was overstated 2.04 times. Details are in [docs/methodology.md](docs/methodology.md#sample-size-and-the-winners-curse-h7).

The analysis was pre-registered and run blind. Quality control was rated without knowing which participant or hospital each scan came from. All code was tested on a shuffled copy of the data before the real results were viewed. Every result is reported.

## Quick start

Requirements: Windows 11 with WSL2 (Ubuntu 24.04), FSL 6.0.7.23, Python 3.12 and R 4.3.3. The R packages are mgcv 1.9.1 and ggplot2 3.4.4. The Python packages are pinned in `requirements.txt`.

Run these in the WSL Ubuntu terminal, from the project folder:

1. Create the environment: `python3 -m venv ~/brainenv`, then `~/brainenv/bin/pip install -r requirements.txt`.
2. Run the unit tests: `~/brainenv/bin/python -m pytest -q`.
3. Check the code: `~/brainenv/bin/ruff check .`

## How to reproduce

The repository holds the code, the small QC record files and the results. It does not hold the IXI scans or the processed volumes, so the steps below rebuild them. Steps 4 to 6 need FSL. The script headers say these steps run overnight for all scans. Steps marked manual need your input. Run the steps in this order, from the project folder in WSL:

1. Download the IXI T1 scans and IXI.xls into `~/ixi/raw` from [the IXI website](https://brain-development.org/ixi-dataset/).
2. Run `~/brainenv/bin/python scripts/01_check_demographics.py`. It writes `data/participants.csv` and `data/pilot_subjects.txt`.
3. Create `data/all_subjects.txt`, with one subject ID per line for each scan that has a recorded age. [NEED SPECIFIC: no script in this repository writes this file.]
4. Run `bash scripts/02_process_t1.sh data/all_subjects.txt`. It runs FSL on each scan and writes `data/volumes.csv`.
5. Run `~/brainenv/bin/python scripts/03_qc_flags.py` to write the automatic flags. Rerun FIRST on the flagged scans with `scripts/04_rerun_first.sh`, as described in its header.
6. Run `bash scripts/05_qc_images_metrics.sh data/all_subjects.txt` and `bash scripts/07_sienax.sh data/all_subjects.txt`. They make the QC images, the image-quality metrics and the head-size estimates.
7. Manual: run `~/brainenv/bin/python scripts/06_rating_sheets.py`, then rate the scans in a browser with `~/brainenv/bin/python scripts/08_rating_tool.py`. Rating rules are in [docs/QC_RATING_GUIDE.md](docs/QC_RATING_GUIDE.md).
8. Run `~/brainenv/bin/python scripts/14_unblind.py`. It writes `data/qc_final.csv` and `results/real/qc_report.txt`.
9. Run `~/brainenv/bin/python scripts/14b_volume_flag_review.py`, then manually fill in the decisions in `data/qc_volume_review.csv`.
10. Run `PYTHON="$HOME/brainenv/bin/python" bash run_all.sh`. It runs the analysis steps 09 to 18 in order.
11. Optional: run `~/brainenv/bin/python scripts/17_brain_image_figures.py`. It needs the FSL outputs in `~/ixi/work`.

## Repository layout

`scripts/` holds the analysis steps 01 to 18. `scripts/pipeline_rules.py` holds the shared QC and brain-age rules.

`sql/` holds the SQLite schema, views and example queries (step 15).

`data/` holds the QC record files that are tracked (`qc_ratings.csv`, `qc_ratings_firstpass.csv`, `qc_review_log.csv`, `qc_volume_review.csv`) and the SQLite database `brain_ageing.db`. Other data files are made by the steps and are not tracked.

`results/real/` holds the results of the real analysis. `results/shuffled/` holds the blind analysis on shuffled data. Those results are meaningless and are kept as a record.

`docs/` holds the methodology, the QC rating guide and the diagrams in `docs/images/`.

`tests/` holds the unit tests for the shared rules. `.github/workflows/tests.yml` runs ruff and pytest on each push and pull request.

## Limitations

Each participant has one scan, so the lifespan curves compare different people. The IXI dataset is described as healthy adults, so the results do not describe people with brain disease. Whole-brain ratings had low agreement (weighted kappa 0.22). The brain age models use 18 regional volumes only. The full list is in [docs/methodology.md](docs/methodology.md#limitations).

## Future work

The retest was done 2 days after the main rating. The pre-registration asked for at least one week, so a retest at that interval has not been done.

Whole-brain rating agreement is low. The distinction between good (0) and minor issue (1) was not reliable, so the ratings need clearer criteria.

The pallidum outlines need a second check, because FIRST segments that structure least reliably.

Voxel-level features have not been tested. The project uses 18 regional volumes only.

H6 has not been tested with training sets of equal size for each site, so scanner effects and sample size are not separated.

## Documentation

The full method, the QC decisions, the results in detail and the deviations from the pre-registration are in [docs/methodology.md](docs/methodology.md). The rating rules are in [docs/QC_RATING_GUIDE.md](docs/QC_RATING_GUIDE.md). The pre-registered plan is in [PREREGISTRATION.md](PREREGISTRATION.md), with a plain-language version in [PREREGISTRATION_PLAIN_LANGUAGE.md](PREREGISTRATION_PLAIN_LANGUAGE.md).

## Data and licence

The code is released under the MIT licence (see [LICENSE](LICENSE)). Each data source keeps its own licence and terms. The only data source named in this README is the [IXI dataset](https://brain-development.org/ixi-dataset/) (Information eXtraction from Images), licensed CC BY-SA 3.0. Raw scans are not included in this repository.

## Author

Michael Goldenitz. [LinkedIn](https://www.linkedin.com/in/michael-goldenitz/)
