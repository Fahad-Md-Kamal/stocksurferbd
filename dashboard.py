import os
import streamlit as st
from matplotlib import pyplot as plt
from stocksurferbd_pkg import CandlestickPlot


def get_history_dir() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "dse_history_data")


@st.cache_data(show_spinner=False)
def list_symbol_files(history_dir: str):
    files = []
    if not os.path.isdir(history_dir):
        return files
    for fname in sorted(os.listdir(history_dir)):
        if fname.lower().endswith((".xlsx", ".xls")):
            symbol = fname.split("_", maxsplit=1)[0]
            files.append((symbol, os.path.join(history_dir, fname)))
    return files


def main():
    st.set_page_config(page_title="StockSurferBD Dashboard", layout="wide")
    st.title("StockSurferBD — Candlestick Dashboard")
    st.caption("Select a company symbol to generate and view its plot.")

    history_dir = get_history_dir()
    symbol_files = list_symbol_files(history_dir)
    if not symbol_files:
        st.error(f"No Excel files found in: {history_dir}")
        return

    symbols = [s for s, _ in symbol_files]
    symbol = st.sidebar.selectbox("Symbol", symbols, index=0)

    st.sidebar.markdown("---")
    data_n = st.sidebar.slider("Data Points (n)", min_value=30, max_value=240, value=90, step=10)
    resample = st.sidebar.checkbox("Resample (Aggregated)", value=True, help="Aggregate to multi-day bars.")
    step = st.sidebar.selectbox("Aggregation Step", options=["1D", "3D", "7D", "14D", "30D"], index=1)

    # Find file path for selected symbol
    file_path = next((fp for s, fp in symbol_files if s == symbol), None)
    if file_path is None:
        st.error("Selected symbol file not found.")
        return

    st.subheader(f"{symbol} — {step}")
    try:
        cd_plot = CandlestickPlot(file_path=file_path, symbol=symbol)
        fig, _ = cd_plot.get_candlestick_fig(data_n=data_n, resample=resample, step=step)
        st.pyplot(fig, clear_figure=True, use_container_width=True)
        plt.close(fig)
    except Exception as e:
        st.warning(f"Unable to render plot: {e}")


if __name__ == "__main__":
    main()
