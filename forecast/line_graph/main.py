import pandas as pd
import datetime
import forecast.line_graph.returnData as returnData
import numpy as np


def split_transactions_by_account(transactions_grouped_by_account, list_accounts, listDatesDaily):
    for dic_transactions in transactions_grouped_by_account:
        list_transactions = dic_transactions['transactions']
        listLabel = []
        for transaction in list_transactions:
            listDatesOccur = returnData.returnListDatesOccur(transaction, listDatesDaily)
            transaction['listDatesOccur'] = listDatesOccur
            listLabel.append(transaction['label'])
            dic_transactions['listLabel'] = listLabel
            for account in list_accounts:
                if account['id'] == dic_transactions['transactions'][0]['account_provider_from__id']:
                    balance_current = float(account['balance'])
                    account_name = account['name']
                    dic_transactions['current_balance'] = balance_current
                    dic_transactions['account_name'] = account_name
                    dic_transactions['account_id'] = account['id']
                    break
    return transactions_grouped_by_account

def main(list_transactions, list_accounts, dateRange):

    today = datetime.date.today()
    listDatesDaily = []
    for day_index in range(dateRange):
        date = today + datetime.timedelta(days=day_index)
        listDatesDaily.append(date)

    df = pd.DataFrame(list_transactions)
    transactions_grouped_by_account = [{'transactions': group.to_dict('records')} for _, group in df.groupby('account_provider_from__id')]

    transactions_grouped_by_account = split_transactions_by_account(transactions_grouped_by_account,
                                                                    list_accounts,
                                                                    listDatesDaily)

    # Loop the dates instead of the dictionary
    for dic_transactions in transactions_grouped_by_account:
        list_transactions = dic_transactions['transactions']
        list_dates_all_transactions = []
        list_dates_all_transfers = []
        for date in listDatesDaily:
            transactions_for_one_date, transfers_for_one_date = returnData.return_transactions_for_one_date(list_transactions, date, dic_transactions['listLabel'])
            list_dates_all_transactions.append(transactions_for_one_date.copy())
            list_dates_all_transfers.append(transfers_for_one_date.copy())
        dic_transactions['list_dates_all_transactions'] = list_dates_all_transactions
        dic_transactions['list_dates_all_transfers'] = list_dates_all_transfers

    # Calculate the balance for each forecasted day (dfSum)
    for dic_transactions in transactions_grouped_by_account:
        list_transactions = dic_transactions['transactions']
        df = pd.DataFrame.from_dict(dic_transactions['list_dates_all_transactions'])
        df = df.set_index('Date')
        df = df.astype(float)

        df['Sum'] = df.sum(axis='columns')
        dfSum = df[['Sum']].copy()
        dic_transactions['dfSum'] = dfSum
        dic_transactions['sumTopCell'] = dfSum.loc[listDatesDaily[0].strftime("%Y-%m-%d"),'Sum']

    # Now handle transfers between accounts
    list_transfer_updates = []
    for dic_transactions in transactions_grouped_by_account:
        list_transactions = dic_transactions['transactions']
        list_dates_all_transfers = dic_transactions['list_dates_all_transfers']
        # Check if the account_provider_to key exists
        for all_transfers_one_date in list_dates_all_transfers:
            for transfer in all_transfers_one_date.values():
                if isinstance(transfer, dict):
                    quantity = float(transfer['quantity'])
                    account_provider_to = transfer['account_provider_to']
                    date = all_transfers_one_date['Date']
                    list_transfer_updates.append({'account_provider_to': account_provider_to, 'quantity': quantity, 'date': date})




    dfSum = pd.DataFrame()
    for dic_transactions in transactions_grouped_by_account:
        dfSum = dic_transactions['dfSum']
        dfSum.loc[listDatesDaily[0].strftime("%Y-%m-%d"),'Sum'] = dic_transactions['sumTopCell'] + dic_transactions['current_balance']
        dfSum = dfSum.cumsum()

        listBalance = dfSum['Sum'].tolist()
        dic_transactions['listBalance'] = listBalance

    listDates = dfSum.index.tolist()

    for dic_transactions in transactions_grouped_by_account:

        for balance_index, (balance, date) in enumerate(zip(dic_transactions['listBalance'], listDates)):

            for transfer in list_transfer_updates:
                if transfer['account_provider_to'] == dic_transactions['account_id']:
                    if transfer['date'] == date:
                        for i in range(balance_index, len(dic_transactions['listBalance'])):
                            dic_transactions['listBalance'][i] += transfer['quantity']

    if len(transactions_grouped_by_account) > 1:
        listBalanceSum = []
        for i in range(len(listDates)):
            value = 0
            for dic_transactions in transactions_grouped_by_account:
                value += dic_transactions['listBalance'][i]
            listBalanceSum.append(value)

        dic_transaction_sum = {'account_name': 'Net Worth', 'listBalance': listBalanceSum}
        transactions_grouped_by_account.append(dic_transaction_sum)



    account_name_and_balances = [{'account': dic_transactions['account_name'], 'list_balance': dic_transactions['listBalance']} for dic_transactions in transactions_grouped_by_account]

    return listDates, account_name_and_balances
