import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import base64
from io import BytesIO

# date on the x axis
def plotLineGraph(D):

    D.index = pd.to_datetime(D.index)

    plt.plot(D)
    plt.gcf().autofmt_xdate()
    # plt.show()
    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    string = base64.b64encode(buf.read())

    return string.decode('utf-8')





