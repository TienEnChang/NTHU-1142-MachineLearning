from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "panel_data"
SOURCE = OUT / "panel_region_year_2016_2023_reduced_features_6_targets_no_population_leakage.csv"
METRICS = OUT / "six_target_panel_region_specific_trend_ols_metrics.csv"
PREDICTIONS = OUT / "six_target_panel_region_specific_trend_ols_predictions.csv"
EFFECTS = OUT / "six_target_panel_region_specific_trend_ols_effects.csv"

REGION = "TOWN_ID"
YEAR = "year"
KEYS = ["COUNTY_ID", "COUNTY", "TOWN_ID", "TOWN", "roc_year", "year"]
TRAIN_YEARS = set(range(2016, 2022))
TEST_YEARS = {2022, 2023}

TARGETS = [
    "population_fluctuations__natural_increase",
    "population_growth_rate_natural",
    "population_fluctuations__social_increase",
    "population_growth_rate_social",
    "population_social_balance_rate",
    "population_log_in_out_migration_ratio",
]


def r2(y_true: pd.Series, y_pred: pd.Series) -> float:
    y = y_true.astype(float).to_numpy()
    pred = y_pred.astype(float).to_numpy()
    sst = np.square(y - y.mean()).sum()
    sse = np.square(y - pred).sum()
    return float(1 - sse / sst) if sst else float("nan")


def rmse(y_true: pd.Series, y_pred: pd.Series) -> float:
    diff = y_true.astype(float).to_numpy() - y_pred.astype(float).to_numpy()
    return float(np.sqrt(np.square(diff).mean()))


def mae(y_true: pd.Series, y_pred: pd.Series) -> float:
    diff = y_true.astype(float).to_numpy() - y_pred.astype(float).to_numpy()
    return float(np.abs(diff).mean())


def validate_panel(df: pd.DataFrame) -> None:
    missing_keys = [col for col in KEYS if col not in df.columns]
    if missing_keys:
        raise ValueError(f"Missing key columns: {missing_keys}")
    missing_targets = [col for col in TARGETS if col not in df.columns]
    if missing_targets:
        raise ValueError(f"Missing target columns: {missing_targets}")
    duplicate_count = int(df.duplicated([REGION, YEAR]).sum())
    if duplicate_count:
        raise ValueError(f"Duplicate {REGION}, {YEAR} rows: {duplicate_count}")

    years = set(df[YEAR].astype(int).unique())
    expected_years = TRAIN_YEARS | TEST_YEARS
    if years != expected_years:
        raise ValueError(f"Expected years {sorted(expected_years)}, found {sorted(years)}")
    region_count = df[REGION].nunique()
    if region_count != 368:
        raise ValueError(f"Expected 368 regions, found {region_count}")
    expected_rows = 368 * len(expected_years)
    if len(df) != expected_rows:
        raise ValueError(f"Expected {expected_rows} rows, found {len(df)}")

    population_columns = [col for col in df.columns if col.startswith("population_")]
    unexpected_population_columns = sorted(set(population_columns) - set(TARGETS))
    if unexpected_population_columns:
        raise ValueError(f"Unexpected non-target population columns: {unexpected_population_columns}")

    missing_target_values = {col: int(df[col].isna().sum()) for col in TARGETS if df[col].isna().any()}
    if missing_target_values:
        raise ValueError(f"Missing target values: {missing_target_values}")


def main() -> None:
    df = pd.read_csv(SOURCE, dtype={"COUNTY_ID": str, "TOWN_ID": str})
    validate_panel(df)

    train_year_mean = df.loc[df[YEAR].isin(TRAIN_YEARS), YEAR].mean()
    df["year_centered_train_mean"] = df[YEAR] - train_year_mean
    df["split"] = np.where(df[YEAR].isin(TRAIN_YEARS), "train", "test")
    train = df[df["split"].eq("train")].copy()

    metric_rows = []
    pred_frames = []
    effect_rows = []

    for target in TARGETS:
        intercepts: dict[str, float] = {}
        slopes: dict[str, float] = {}

        for region_id, group in train.groupby(REGION):
            x = group["year_centered_train_mean"].astype(float)
            y = group[target].astype(float)
            intercept = float(y.mean())
            denominator = float((x**2).sum())
            slope = float((x * (y - intercept)).sum() / denominator) if denominator else 0.0
            intercepts[region_id] = intercept
            slopes[region_id] = slope

            meta = group[["COUNTY_ID", "COUNTY", "TOWN_ID", "TOWN"]].iloc[0].to_dict()
            effect_rows.append(
                {
                    **meta,
                    "target": target,
                    "region_train_intercept": intercept,
                    "region_train_slope": slope,
                    "train_mean_year": train_year_mean,
                }
            )

        prediction = (
            df[REGION].map(intercepts).astype(float)
            + df[REGION].map(slopes).astype(float) * df["year_centered_train_mean"].astype(float)
        )

        for split, frame in [("train", df[df["split"].eq("train")]), ("test", df[df["split"].eq("test")]), ("all", df)]:
            frame_prediction = prediction.loc[frame.index]
            metric_rows.append(
                {
                    "target": target,
                    "split": split,
                    "n": len(frame),
                    "r2": r2(frame[target], frame_prediction),
                    "rmse": rmse(frame[target], frame_prediction),
                    "mae": mae(frame[target], frame_prediction),
                    "formula": f"{target} ~ C({REGION}) + C({REGION}):year_centered_train_mean",
                    "train_years": "2016-2021",
                    "test_years": "2022-2023",
                    "train_mean_year": train_year_mean,
                    "slope_mean": float(np.mean(list(slopes.values()))),
                    "slope_std": float(np.std(list(slopes.values()))),
                    "slope_min": float(np.min(list(slopes.values()))),
                    "slope_max": float(np.max(list(slopes.values()))),
                }
            )

            preds = frame[KEYS + ["split"]].copy()
            preds["target"] = target
            preds["actual"] = frame[target].astype(float)
            preds["prediction"] = frame_prediction.astype(float)
            preds["residual"] = preds["actual"] - preds["prediction"]
            pred_frames.append(preds)

    metrics = pd.DataFrame(metric_rows)
    predictions = pd.concat(pred_frames, ignore_index=True)
    effects = pd.DataFrame(effect_rows)

    metrics.to_csv(METRICS, index=False, encoding="utf-8-sig")
    predictions.to_csv(PREDICTIONS, index=False, encoding="utf-8-sig")
    effects.to_csv(EFFECTS, index=False, encoding="utf-8-sig")

    print(f"Source: {SOURCE}")
    print(f"Wrote {METRICS}")
    print(f"Wrote {PREDICTIONS}")
    print(f"Wrote {EFFECTS}")
    print(f"Modeled targets: {metrics['target'].nunique()}")
    print(
        metrics[metrics["split"].eq("test")][
            ["target", "n", "r2", "rmse", "mae", "slope_mean", "slope_std"]
        ]
        .sort_values("r2", ascending=False)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
