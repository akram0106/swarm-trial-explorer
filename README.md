# Swarm Trial Explorer and precursor dashboards

Explore course-provided drone-swarm telemetry from repeated trials and inspect individual flights. Python, pandas, NumPy, Plotly, HTML, JavaScript and WebGL. Computes minimum model-scaled pair distance, RMS spread and directional alignment. Supports synchronized 3D flight comparisons, adjustable event thresholds, consecutive-sample detection, saved snapshots and linked timelines. A1 covers a single eight-drone flight and A2 adds coordination and pair-level exploration.

## Academic context and attribution

Akram’s individual technical implementation. Submitted coursework paperwork listed Yahya Bouha, who did not contribute to the implementation, according to Akram. The original A3 AI disclosure identifies separate contributions to data review, classmate sessions and documentation. A1 explored one flight, A2 added coordination analysis with disclosed Gemini assistance, and A3 compared repeated trials. Teammate consent has been confirmed by Akram. Course publication permission remains to be checked.

## Run

From this directory, install dependencies with `python -m pip install -r requirements.txt` in a virtual environment.

Entry point: `python src/build_dashboard.py`.

## Course evidence and limitations

The A3 report gives 2,160 simulated trials across 216 conditions and 24 detailed flights with 1,724 mission samples. The A2 report documents six experiments and 446 mission samples. Each assignment folder contains its own report.pdf. In the selected eight-drone continuous-method comparison, all 10 trials per condition reached the goal. Forest completion times were 12.2–13.6 s at zero noise and 13.8–16.6 s at 0.048 m nominal noise. Funnel at 0.048 m took 8.0–8.6 s. A 0.30 m versus 0.40 m scan with a three-sample minimum found zero versus five events in the selected baseline flight. Retest notes record two task completions for P2 but also note a help request with unspecified assistance. Treat those observations as conditional results.

## Local preparation

Python sources parsed; application execution pending. Course measurements have not been reproduced here.

Selected files: `src/build_dashboard.py`, `src/dashboard.html`.

Place authorized telemetry under `data/` with `experiments.csv` and the four CSV files read from `data/A3/`. Run the builder and open `visualization/index.html`.

## Data availability

The original dataset is excluded because redistribution rights have not been verified. Supply data you are authorized to use locally.
