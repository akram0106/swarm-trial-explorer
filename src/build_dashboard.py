"""Build the standalone trial explorer and export mission-frame metrics."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "visualization/index.html"
METRIC_CSV = ROOT / "derived/swarm_metrics.csv"
POSITION = ["x_m", "y_m", "z_m"]
VELOCITY = ["vx_m_s", "vy_m_s", "vz_m_s"]


def compute_metrics(trajectories, experiments):
    rows = []
    metadata = experiments.set_index("experiment_id")
    mission = trajectories.loc[trajectories["phase"].eq("mission")].sort_values(
        ["experiment_id", "sample_index", "drone_id"]
    )
    for experiment_id, flight in mission.groupby("experiment_id", sort=False):
        exp = metadata.loc[experiment_id]
        scales = exp[["distance_scale_x", "distance_scale_y", "distance_scale_z"]].to_numpy(float)
        for sample_index, frame in flight.groupby("sample_index", sort=False):
            positions = frame[POSITION].to_numpy()
            velocities = frame[VELOCITY].to_numpy()
            ids = frame["drone_id"].to_numpy()
            spread = np.sqrt(np.mean(np.sum((positions - positions.mean(axis=0)) ** 2, axis=1)))
            distances = np.linalg.norm((positions[:, None] - positions) * scales, axis=2)
            np.fill_diagonal(distances, np.inf)
            # Columns already follow drone ID order, so stable sorting resolves ties.
            k = min(int(exp["neighbor_count"]), len(frame) - 1)
            neighbors = np.argsort(distances, axis=1, kind="stable")[:, :k]
            source = np.repeat(np.arange(len(frame)), k)
            target = neighbors.ravel()
            speeds = frame["logged_speed_m_s"].to_numpy()
            valid = (speeds[source] > 1e-8) & (speeds[target] > 1e-8)
            source, target = source[valid], target[valid]
            alignment = np.nan
            if len(source):
                dots = np.sum(velocities[source] * velocities[target], axis=1)
                alignment = np.clip(dots / (speeds[source] * speeds[target]), -1, 1).mean()
            a, b = np.unravel_index(distances.argmin(), distances.shape)
            has_pair = a != b
            rows.append(dict(experiment_id=experiment_id, sample_index=sample_index,
                             time_s=frame["time_s"].iloc[0], rms_spread_m=spread,
                             d_min_model_m=distances[a, b] if has_pair else np.nan,
                             closest_a=ids[a] if has_pair else None, closest_b=ids[b] if has_pair else None,
                             direction_alignment=alignment, valid_directed_pairs=len(source)))
    return pd.DataFrame(rows)


def main():
    tables = {name.upper(): pd.read_csv(DATA / "A3" / f"{name}.csv", float_precision="round_trip")
              for name in ("trajectories", "obstacles", "goals")}
    tables["EXPERIMENTS"] = pd.read_csv(DATA / "experiments.csv", float_precision="round_trip")
    columns = ["environment", "method", "swarm_size", "noise_nominal_m", "experiment_id",
               "trial_id", "trajectory_available", "reached_goal_source", "completion_time_if_reached_s"]
    tables["TRIALS"] = pd.read_csv(DATA / "A3/experiment_summary.csv", usecols=columns)
    trajectories = tables["TRAJECTORIES"]
    trajectories["logged_speed_m_s"] = np.linalg.norm(trajectories[VELOCITY], axis=1)
    metrics = tables["METRICS"] = compute_metrics(trajectories, tables["EXPERIMENTS"])
    html = Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8-sig")
    for name, table in tables.items():
        payload = table.to_json(orient="records", double_precision=15)
        html = html.replace(f"/*{name}*/", payload.replace("</", "<\\/"))
    # Include all inputs that affect the view so imports can detect a different dataset.
    dataset_hash = sha256()
    for name in sorted(tables.keys() - {"METRICS"}):
        dataset_hash.update(name.encode("ascii"))
        dataset_hash.update(tables[name].to_json(orient="records", double_precision=15).encode("utf-8"))
    html = html.replace("/*DATASET_ID*/", f'"{dataset_hash.hexdigest()}"')
    METRIC_CSV.parent.mkdir(exist_ok=True)
    metrics.to_csv(METRIC_CSV, index=False)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(html.replace("/*PLOTLY*/", get_plotlyjs()), encoding="utf-8")


if __name__ == "__main__":
    main()
