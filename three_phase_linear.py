import pandas as pd
from pathlib import Path


def train_validate_split(df, date_col, n_valid_weeks=8):
    df = df.sort_values(date_col)
    unique_dates = df[date_col].unique()
    if len(unique_dates) <= n_valid_weeks:
        raise ValueError("Not enough history for given validation window")
    split_point = unique_dates[-n_valid_weeks]
    train = df[df[date_col] < split_point].copy()
    valid = df[df[date_col] >= split_point].copy()
    return train, valid


def simple_weekly_forecast(train, horizon=12, date_col="week_start", group_col="sku_id", target_col="qty"):
    train = train.copy()
    train[date_col] = pd.to_datetime(train[date_col])
    last_date = train[date_col].max()

    history = train.groupby(group_col)[target_col].tail(8).groupby(train[group_col]).mean()

    future_rows = []
    for sku_id, avg_qty in history.items():
        for h in range(1, horizon + 1):
            future_date = last_date + pd.Timedelta(weeks=h)
            future_rows.append({
                "week_start": future_date.strftime("%Y-%m-%d"),
                "sku_id": sku_id,
                "forecast_qty": float(round(avg_qty, 2))
            })
    return pd.DataFrame(future_rows)


def run_three_phase_pipeline(
    input_csv: str = "dataset_pcs.csv",
    output_csv: str = "pcs_three_phase_forecast.csv",
    date_col: str = "week_start",
    group_col: str = "sku_id",
    target_col: str = "qty",
    validation_weeks: int = 8,
    horizon_weeks: int = 12,
) -> None:
    path = Path(input_csv)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    df = pd.read_csv(path)
    train, valid = train_validate_split(df, date_col, n_valid_weeks=validation_weeks)

    # naive check: mean absolute error of using last 4-week average to predict validation
    train_last = train.groupby(group_col)[target_col].tail(4).groupby(train[group_col]).mean()
    merged = valid.merge(train_last.rename("baseline"), on=group_col, how="left")
    merged["baseline_mae"] = (merged[target_col] - merged["baseline"]).abs()
    baseline_mae = merged["baseline_mae"].mean()
    print(f"Baseline MAE on validation window: {baseline_mae:.2f}")

    forecast_df = simple_weekly_forecast(train, horizon=horizon_weeks,
                                         date_col=date_col, group_col=group_col,
                                         target_col=target_col)
    forecast_df.to_csv(output_csv, index=False)
    print(f"Saved forecast to {output_csv}")


if __name__ == "__main__":
    run_three_phase_pipeline()
