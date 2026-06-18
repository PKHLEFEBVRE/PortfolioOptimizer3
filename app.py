import streamlit as st
import pandas as pd
import numpy as np

# Import our custom modules
import mylibrary
import optimizer
import database

st.set_page_config(page_title="Portfolio Optimizer Dashboard", layout="wide")

# Available strategies from the VBA code
STRATEGIES = [
    "ERC UNCSTRD",
    "ER/VOL",
    "SHARPE",
    "CUSTOM",
    "MEAN",
    "MIN VAR",
    "KELLY",
    "EQUAL WEIGHT"
]

def load_portfolio():
    if "portfolio" not in st.session_state:
        st.session_state.portfolio = mylibrary.get_portfolio()
    return st.session_state.portfolio

def main():
    st.title("Portfolio Optimizer Dashboard")

    port = load_portfolio()

    # Create tabs
    tab1, tab2, tab3 = st.tabs(["Dashboard (Inputs)", "Optimization & Results", "History"])

    with tab1:
        st.header(f"Portfolio: {port.name}")
        st.write("Update your target prices, probabilities, constraints and convictions below.")

        # Prepare data for the data editor
        data = []
        for asset_name, pos in port.positions.items():
            data.append({
                "Asset": asset_name,
                "Current Price": pos.currentPrice,
                "Conviction": pos.conviction,
                "Target Price (TP)": pos.TP,
                "TP Proba": pos.TPProba,
                "Stop Price (SP)": pos.SP,
                "SP Proba": pos.SPProba,
                "Min Weight": pos.minWeight,
                "Max Weight": pos.maxWeight,
                "Expected Return": pos.expectedReturn
            })

        df = pd.DataFrame(data)

        # Data editor allowing the user to change inputs
        edited_df = st.data_editor(
            df,
            disabled=["Asset", "Current Price", "Expected Return"], # Don't allow editing these
            hide_index=True,
            use_container_width=True,
            key="data_editor"
        )

        # Apply changes immediately to session state portfolio
        for index, row in edited_df.iterrows():
            asset_name = row["Asset"]
            pos = port.positions[asset_name]

            # Update attributes
            pos.conviction = row["Conviction"]
            pos.TP = row["Target Price (TP)"]
            pos.TPProba = row["TP Proba"]
            pos.SP = row["Stop Price (SP)"]
            pos.SPProba = row["SP Proba"]
            pos.minWeight = row["Min Weight"]
            pos.maxWeight = row["Max Weight"]

            # Recompute expected return
            pos.computeExpectedReturn()

    with tab2:
        st.header("Optimization")
        selected_strategy = st.selectbox("Select Strategy", STRATEGIES)

        if st.button("Run Optimization"):
            # Ensure latest expected returns are captured before optimization
            for _, pos in port.positions.items():
                pos.computeExpectedReturn()

            st.session_state.portfolio = optimizer.optimize_portfolio(port, selected_strategy)

            # Save to database
            database.save_portfolio_history(st.session_state.portfolio, selected_strategy)

            st.success(f"Optimization ({selected_strategy}) completed and saved to history!")

        # Display current weights
        st.subheader("Current Weights")
        weights_data = []
        for asset_name, pos in st.session_state.portfolio.positions.items():
            w = st.session_state.portfolio.weights.get(asset_name, 0.0)
            weights_data.append({"Asset": asset_name, "Weight": f"{w*100:.2f}%", "Expected Return": f"{pos.expectedReturn*100:.2f}%"})

        weights_df = pd.DataFrame(weights_data)
        st.table(weights_df)

    with tab3:
        st.header("Historical Runs")
        history_df = database.get_history_df()

        if not history_df.empty:
            st.dataframe(history_df, use_container_width=True)

            # Provide CSV download
            csv = history_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download History as CSV",
                data=csv,
                file_name='portfolio_history.csv',
                mime='text/csv',
            )
        else:
            st.info("No history found. Run an optimization first.")

if __name__ == "__main__":
    main()
