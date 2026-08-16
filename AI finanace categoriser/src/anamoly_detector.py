import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_anomalies(df):
    """
    Detect unusually high transaction amounts
    using Isolation Forest.
    """

    df = df.copy()

    # Need enough transactions for meaningful detection
    if len(df) < 5:
        df["Is_Anomaly"] = False
        return df

    # Train Isolation Forest
    model = IsolationForest(
        contamination="auto",
        random_state=42
    )

    # Use transaction amount for anomaly detection
    predictions = model.fit_predict(
        df[["Amount"]]
    )

    # Isolation Forest:
    #  1  = normal
    # -1  = anomaly
    df["Is_Anomaly"] = predictions == -1

    return df