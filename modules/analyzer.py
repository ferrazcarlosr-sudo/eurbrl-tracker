import pandas as pd
from config import MONTHLY_CHANGE_THRESHOLD

MONTH_NAMES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}


def resample_monthly(df: pd.DataFrame) -> pd.DataFrame:
    return df["rate"].resample("ME").last().to_frame()


def detect_significant_monthly_events(df: pd.DataFrame) -> list:
    monthly = resample_monthly(df)
    monthly["pct_change"] = monthly["rate"].pct_change()
    monthly["prev_rate"]  = monthly["rate"].shift(1)
    monthly = monthly.dropna()

    events = []
    for date, row in monthly.iterrows():
        if abs(row["pct_change"]) >= MONTHLY_CHANGE_THRESHOLD:
            events.append({
                "date":       date.strftime("%Y-%m-%d"),
                "year":       date.year,
                "month":      date.month,
                "month_name": MONTH_NAMES_PT[date.month],
                "from_rate":  round(float(row["prev_rate"]), 4),
                "to_rate":    round(float(row["rate"]), 4),
                "pct_change": round(float(row["pct_change"]) * 100, 2),
                "direction":  "up" if row["pct_change"] > 0 else "down",
            })
    return events
