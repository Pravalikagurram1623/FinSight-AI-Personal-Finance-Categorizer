import pandas as pd



REQUIRED_COLUMNS = ["Date", "Description", "Amount"]


def validate_columns(df):
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        return False, missing_columns

    return True, []


def clean_transactions(df):
    df = df.copy()

    df.columns = df.columns.str.strip()

    df = df.dropna(how="all")

    df["Description"] = (
        df["Description"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df = df.dropna(subset=["Date", "Amount"])

    df = df[df["Description"] != ""]

    df = df[df["Amount"] != 0]

    df = df.reset_index(drop=True)

    return df


def get_total_spending(df):
    return df["Amount"].sum()


def get_average_transaction(df):
    return df["Amount"].mean()


def get_highest_transaction(df):
    return df["Amount"].max()


def get_transaction_count(df):
    return len(df)


def get_category_spending(df):
    return (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )


def get_monthly_spending(df):
    monthly_spending = (
        df.groupby(df["Date"].dt.to_period("M"))["Amount"]
        .sum()
    )

    monthly_spending.index = monthly_spending.index.astype(str)

    return monthly_spending
def generate_insights(df):
    insights = []

    if df.empty:
        return ["No transaction data available."]

    total_spending = df["Amount"].sum()

    # Highest spending category
    category_spending = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    if not category_spending.empty:
        highest_category = category_spending.index[0]
        highest_amount = category_spending.iloc[0]

        percentage = (
            highest_amount / total_spending
        ) * 100

        insights.append(
            f"💡 {highest_category} is your highest "
            f"spending category at ₹{highest_amount:,.2f} "
            f"({percentage:.1f}% of total spending)."
        )

    # Average transaction
    average_transaction = df["Amount"].mean()

    insights.append(
        f"📊 Your average transaction amount is "
        f"₹{average_transaction:,.2f}."
    )

    # Highest transaction
    highest_transaction = df.loc[
        df["Amount"].idxmax()
    ]

    insights.append(
        f"🔎 Your highest transaction is "
        f"₹{highest_transaction['Amount']:,.2f} "
        f"for {highest_transaction['Description']}."
    )

    # Anomaly insights
    if "Is_Anomaly" in df.columns:

        anomalies = df[df["Is_Anomaly"]]

        if not anomalies.empty:

            largest_anomaly = anomalies.loc[
                anomalies["Amount"].idxmax()
            ]

            insights.append(
                f"⚠️ ₹{largest_anomaly['Amount']:,.2f} "
                f"({largest_anomaly['Description']}) "
                f"was identified as potentially unusual "
                f"compared with your transaction pattern."
            )

        else:
            insights.append(
                "✅ No unusually large transactions "
                "were detected."
            )

    return insights