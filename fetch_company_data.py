#!/usr/bin/env python

__author__ = "Sk Farhad"
__copyright__ = "Copyright (c) 2024 The Python Packaging Authority"


import os
import pandas as pd

from stocksurferbd_pkg import FundamentalData, PriceData

HISTORY_FOLDER = "company_info"
os.makedirs(HISTORY_FOLDER, exist_ok=True)

loader = FundamentalData()
hist_loader = PriceData()
hist_loader.save_current_data(file_name='dse_current_data.xlsx', market='DSE')

def get_all_company_data():
    df = pd.read_excel('dse_current_data.xlsx')
    symbols = df['TRADING_CODE'].values.tolist()
    # print(symbols)
    for symbol in symbols:
        try:
            loader.save_company_data(symbol, path=HISTORY_FOLDER)
        except Exception as e:
            print(str(e))


get_all_company_data()
# loader.save_company_data('ACI')
