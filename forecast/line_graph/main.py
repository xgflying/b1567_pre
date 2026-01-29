import pandas as pd
import datetime
import forecast.line_graph.returnData as returnData


def _build_forecast_dates(date_range: int) -> tuple[list[datetime.date], pd.Index]:
    today = datetime.date.today()
    dates = [today + datetime.timedelta(days=i) for i in range(date_range)]
    date_index = pd.Index([d.strftime("%Y-%m-%d") for d in dates], name="Date")
    return dates, date_index


def _accounts_to_df(list_accounts: list[dict]) -> pd.DataFrame:
    accounts_df = pd.DataFrame(list_accounts)
    if accounts_df.empty:
        return accounts_df

    accounts_df = accounts_df.rename(
        columns={"id": "account_id", "name": "account_name", "balance": "balance"}
    )
    accounts_df["balance"] = accounts_df["balance"].astype(float)
    return accounts_df[["account_id", "account_name", "balance"]].set_index("account_id")


def _transactions_to_occurrences(
    list_transactions: list[dict],
    list_dates_daily: list[datetime.date],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    date_set = set(list_dates_daily)
    occurrence_rows: list[dict] = []
    transfer_rows: list[dict] = []

    for transaction in list_transactions:
        dates_occur = returnData.returnListDatesOccur(transaction, list_dates_daily)
        account_id = transaction.get("account_provider_from__id")
        label = transaction.get("label")
        amount = float(transaction.get("transaction") or 0)
        account_provider_to = transaction.get("account_provider_to")
        is_transfer = not pd.isna(account_provider_to) if "account_provider_to" in transaction else False

        for d in dates_occur:
            if d not in date_set:
                continue
            date_str = d.strftime("%Y-%m-%d")
            occurrence_rows.append(
                {"account_id": account_id, "Date": date_str, "label": label, "amount": amount}
            )
            if is_transfer:
                transfer_rows.append(
                    {"account_to": account_provider_to, "Date": date_str, "quantity": amount * -1.0}
                )

    occurrences_df = pd.DataFrame(occurrence_rows)
    transfers_df = pd.DataFrame(transfer_rows)
    return occurrences_df, transfers_df


def _daily_amount_pivot(
    occurrences_df: pd.DataFrame,
    date_index: pd.Index,
) -> pd.DataFrame:
    if occurrences_df.empty:
        return pd.DataFrame(index=date_index)

    daily_amounts = (
        occurrences_df.groupby(["account_id", "Date"], as_index=False)["amount"].sum()
    )
    pivot = (
        daily_amounts.pivot(index="Date", columns="account_id", values="amount")
        .reindex(date_index, fill_value=0)
        .sort_index()
    )
    return pivot


def _daily_transfer_pivot(
    transfers_df: pd.DataFrame,
    date_index: pd.Index,
) -> pd.DataFrame:
    if transfers_df.empty:
        return pd.DataFrame(index=date_index)

    daily_transfers = (
        transfers_df.groupby(["account_to", "Date"], as_index=False)["quantity"].sum()
    )
    pivot = (
        daily_transfers.pivot(index="Date", columns="account_to", values="quantity")
        .reindex(date_index, fill_value=0)
        .sort_index()
    )
    return pivot

def main(list_transactions, list_accounts, dateRange):
    list_dates_daily, date_index = _build_forecast_dates(int(dateRange))
    listDates = date_index.tolist()

    accounts_df = _accounts_to_df(list_accounts)
    if accounts_df.empty:
        return listDates, []

    occurrences_df, transfers_df = _transactions_to_occurrences(
        list_transactions, list_dates_daily
    )
    outgoing_pivot = _daily_amount_pivot(occurrences_df, date_index)
    incoming_pivot = _daily_transfer_pivot(transfers_df, date_index)

    account_name_and_balances: list[dict] = []
    balance_series_by_account: dict[int, pd.Series] = {}
    zeros = pd.Series(0.0, index=date_index)

    for account_id, row in accounts_df.iterrows():
        current_balance = float(row["balance"])
        outgoing = outgoing_pivot[account_id] if account_id in outgoing_pivot.columns else zeros
        incoming = incoming_pivot[account_id] if account_id in incoming_pivot.columns else zeros

        daily_delta = outgoing + incoming
        balances = current_balance + daily_delta.cumsum()

        balance_series_by_account[account_id] = balances
        account_name_and_balances.append(
            {"account": row["account_name"], "list_balance": balances.tolist()}
        )

    if len(balance_series_by_account) > 1:
        net_worth = pd.DataFrame(balance_series_by_account).sum(axis=1)
        account_name_and_balances.append(
            {"account": "Net Worth", "list_balance": net_worth.tolist()}
        )

    return listDates, account_name_and_balances
