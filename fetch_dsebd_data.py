#!/usr/bin/env python

__author__ = "Sk Farhad"
__copyright__ = "Copyright (c) 2024 The Python Packaging Authority"

import os
import sys
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

from stocksurferbd_pkg import PriceData


CUR_FILE_NAME = 'dsebd_current_data.xlsx'
HISTORY_FOLDER = 'dse_history_data'
os.makedirs(HISTORY_FOLDER, exist_ok=True)


loader = PriceData()


def append_historical_data(symbol, df_cur, csv_path=''):
    csv_path = os.path.join(csv_path, symbol + "_history_data.xlsx")
    df_history = pd.read_csv(
        csv_path,
        sep=r'\s*,\s*',
        header=0,
        encoding='ascii',
        engine='python',
    )
    dates = df_history['DATE'].values
    # print(df_history.head())
    latest_date = df_cur[df_cur['TRADING_CODE'] == symbol]['DATE'].values[0]
    cur_row = df_cur[df_cur['TRADING_CODE'] == symbol]
    data_dict = {
        'DATE': latest_date,
        'TRADING_CODE': symbol,
        'LTP': cur_row['LTP'].values[0],
        'HIGH': cur_row['HIGH'].values[0],
        'LOW': cur_row['LOW'].values[0],
        'OPENP': cur_row['LTP'].values[0],
        'CLOSEP': cur_row['LTP'].values[0],
        'YCP': cur_row['YCP'].values[0],
        'TRADE': cur_row['TRADE'].values[0],
        'VALUE_MN': cur_row['VALUE_MN'].values[0],
        'VOLUME': cur_row['VOLUME'].values[0],
    }
    if latest_date not in dates:
        df_history = df_history.append(
            data_dict,
            ignore_index=True
        )
    else:
        df_history.loc[df_history['DATE'] == latest_date, data_dict.keys()] = data_dict.values()

    df_history['DATE'] = pd.to_datetime(df_history['DATE'])
    df_history.sort_values(by='DATE', inplace=True)
    df_history.reset_index(inplace=True)
    del df_history['index']
    df_history.to_csv(csv_path, index=False)


def _fetch_single_symbol(sym):
    local_loader = PriceData()
    local_loader.save_history_data(
        sym, file_path=HISTORY_FOLDER, file_name=sym + '_history_data.xlsx'
    )


def fetch_all_stock_data(max_workers=16, limit=None):
    loader.save_current_data(file_name=CUR_FILE_NAME)
    df = pd.read_excel(CUR_FILE_NAME)
    symbols = df['TRADING_CODE'].values
    target_symbols = symbols[:limit] if isinstance(limit, int) and limit > 0 else symbols

    print(f"Starting downloads for {len(target_symbols)} symbols with {max_workers} workers...")
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_fetch_single_symbol, sym): sym for sym in target_symbols}
        for future in as_completed(futures):
            sym = futures[future]
            try:
                future.result()
                print('Downloading ' + sym + ' Finished!')
            except Exception as e:
                print('ERROR ' + sym + ': ' + str(e))
    print('Data extraction finished')


def _append_single_symbol(sym, df_cur):
    append_historical_data(sym, df_cur, csv_path=HISTORY_FOLDER)


def append_all_stock_data(max_workers=16, limit=None):
    loader.save_current_data(file_name=CUR_FILE_NAME)
    df_cur = pd.read_excel(CUR_FILE_NAME)
    symbols = df_cur['TRADING_CODE'].values
    target_symbols = symbols[:limit] if isinstance(limit, int) and limit > 0 else symbols

    print(f"Starting append for {len(target_symbols)} symbols with {max_workers} workers...")
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_append_single_symbol, sym, df_cur): sym for sym in target_symbols}
        for future in as_completed(futures):
            sym = futures[future]
            try:
                future.result()
                print('Appending ' + sym + ' Finished!')
            except Exception as e:
                print(sym + ' ERROR: ' + str(e))
    print('Data extraction finished')


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Fetch or append DSEBD data with concurrency")
    parser.add_argument("--mode", choices=["fetch", "append"], default="fetch", help="Operation mode")
    parser.add_argument("--workers", type=int, default=4, help="Number of concurrent workers")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of symbols to process")
    args = parser.parse_args()

    if args.mode == "fetch":
        fetch_all_stock_data(max_workers=args.workers, limit=args.limit)
    else:
        append_all_stock_data(max_workers=args.workers, limit=args.limit)

