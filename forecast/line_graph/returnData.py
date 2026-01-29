import datetime
import pandas as pd
from dateutil.relativedelta import relativedelta

def returnListDatesOccur(transaction, listDatesDaily):
    yearly = 0
    monthly = 0
    weekly = 0
    if transaction['occurrence'] == 'Yearly':
        yearly = 1
    elif transaction['occurrence'] == 'Monthly':
        monthly = 1
    elif transaction['occurrence'] == 'Weekly':
        weekly = 1
    else:
        print('The occurrence must either be Yearly, Monthly, Weekly or Once. But ' + transaction['occurrence'] + ' was found.')
    dateFuture = transaction['date_start']
    datesOccur = [dateFuture]
    if type(transaction['date_end']) != type(datetime.date.today()):
        dateEnd = listDatesDaily[-1]
    else:
        dateEnd = transaction['date_end']

    if transaction['occurrence'] != 'Once':
        while dateFuture <= dateEnd:
            dateFuture += relativedelta(years=yearly, months=monthly, weeks=weekly)
            datesOccur.append(dateFuture)
    return datesOccur

def return_transactions_for_one_date(list_transactions, date, labels):
    transactions_for_one_date = {}
    transfers_for_one_date = {}
    dateFormatted = date.strftime("%Y-%m-%d")
    transactions_for_one_date.update({'Date': dateFormatted})
    transfers_for_one_date.update({'Date': dateFormatted})
    for transaction in list_transactions:
        listDatesOccur = transaction['listDatesOccur']
        if not pd.isna(transaction['account_provider_to']):
            transfer = True
        else:
            transfer = False
        # If date is in dates then the transaction is assigned to the value otherwise 0.
        # for label in labels:
        transfers_for_one_date[transaction['label']] = None
        if date in listDatesOccur:
            # Should I put this data straight into a dataset?
            transactions_for_one_date[transaction['label']] = transaction['transaction']
            if transfer:
                transfers_for_one_date[transaction['label']] = {'account_provider_to': transaction['account_provider_to'], 'quantity': transaction['transaction'] * -1}
        else:
            transactions_for_one_date[transaction['label']] = 0

    
        # df = df._append(pd.DataFrame.from_dict(dicDate, orient='index').T)
        # print(df)
    return transactions_for_one_date, transfers_for_one_date

        

        
