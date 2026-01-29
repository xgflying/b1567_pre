import datetime
import pandas as pd
from dateutil.relativedelta import relativedelta

def df_for_all_transaction_dates(dicInput, listDatesDaily, df):
    yearly = 0
    monthly = 0
    weekly = 0
    oneOff = 0
    if dicInput['occurrence'] == 'yearly':
         yearly = 1
    elif dicInput['occurrence'] == 'monthly':
        monthly = 1
    elif dicInput['occurrence'] == 'weekly':
        weekly = 1
    else:
        print('The occurence must either be yearly, monthly, weekly or once. But ' + dicInput['occurrence'] + ' was found.')

    listDicAllDates = []
    dicAllDates = {}
    # today = datetime.date.today()
    dateFuture = dicInput['dateStart']
    datesOccur = [dateFuture]
    if type(dicInput['dateEnd']) != type(datetime.date.today()):
        dateEnd = listDatesDaily[-1]
    else:
        dateEnd = dicInput['dateEnd']

    if dicInput['occurrence'] != 'once':
        while dateFuture <= dateEnd:
            dateFuture += relativedelta(years=yearly, months=monthly, weeks=weekly)
            datesOccur.append(dateFuture)
        
    for date in listDatesDaily:
        # If date is in dates then the transaction is assigned to the value otherwise 0.
        
        if date in datesOccur:
            # Should I put this data straight into a dataset?
            dateFormatted = date.strftime("%Y-%m-%d")
            dicAllDates[dateFormatted] = dicInput['transaction']
        else:
            dateFormatted = date.strftime("%Y-%m-%d")
            dicAllDates[dateFormatted] = 0
    print(dicAllDates)
    df = df._append(pd.DataFrame.from_dict(dicAllDates, orient='index').T)
    # print(df)
    return df

    

    
