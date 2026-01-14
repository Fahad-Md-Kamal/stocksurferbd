import os
from stocksurferbd_pkg import CandlestickPlot
from matplotlib import pyplot as plt

HISOTRY_DIRECTORY = "./dse_history_data"
OUTPUT_DIR = "./price_plots"

os.makedirs(OUTPUT_DIR, exist_ok=True)
all_files = sorted(os.listdir(HISOTRY_DIRECTORY))

for file in all_files:
    if not file.lower().endswith((".xlsx", ".xls")):
        continue

    symbol = file.split("_", maxsplit=1)[0]
    cd_plot = CandlestickPlot(file_path=f"{HISOTRY_DIRECTORY}/{file}", symbol=symbol)
    try:
        fig, _ = cd_plot.get_candlestick_fig(
            data_n=90,
            resample=True,
            step="3D",
        )

        out_path = os.path.join(OUTPUT_DIR, f"{symbol}_3D.png")
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"Saved: {out_path}")
    except Exception as e:
        print(f"Skipped {symbol} due to error: {e}")
