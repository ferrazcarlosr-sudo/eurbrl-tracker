import warnings
import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from config import FORECAST_DAYS

warnings.filterwarnings("ignore")


def _is_stationary(series: pd.Series) -> bool:
    result = adfuller(series.dropna())
    return result[1] < 0.05


def fit_and_forecast(df: pd.DataFrame) -> dict:
    series = df["rate"].resample("D").last().ffill()

    d = 0 if _is_stationary(series) else 1
    order = (1, d, 1)

    try:
        model = ARIMA(series, order=order)
        fit   = model.fit()
    except Exception:
        model = ARIMA(series, order=(0, 1, 1))
        fit   = model.fit()

    forecast   = fit.get_forecast(steps=FORECAST_DAYS)
    mean_vals  = forecast.predicted_mean
    conf_int   = forecast.conf_int(alpha=0.2)

    last_date  = series.index[-1]
    dates      = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=FORECAST_DAYS, freq="D")

    return {
        "dates":       [d.strftime("%Y-%m-%d") for d in dates],
        "values":      [round(float(v), 4) for v in mean_vals],
        "lower_bound": [round(float(v), 4) for v in conf_int.iloc[:, 0]],
        "upper_bound": [round(float(v), 4) for v in conf_int.iloc[:, 1]],
    }
