import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_NAME = "history.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create the history table matching the columns of the VBA history dump
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS portfolio_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        port_name TEXT,
        strategy TEXT,
        port_ds_beta_factor REAL,
        port_cvar_factor REAL,
        port_semidev_factor REAL,
        port_hist_mdd_factor REAL,
        port_final_risk_factor REAL,
        port_ann_log_ret REAL,
        port_vol REAL,
        port_sharpe REAL,
        port_mdd REAL,
        port_mdd_len REAL,
        port_var REAL,
        port_c_var REAL,
        port_semidev REAL,
        port_downside_beta REAL,
        asset_name TEXT,
        asset_weight REAL,
        conviction REAL,
        tp REAL,
        tp_proba REAL,
        sp REAL,
        sp_proba REAL,
        expected_return REAL,
        target_date TEXT,
        min_weight REAL,
        max_weight REAL,
        asset_ann_log_ret REAL,
        asset_vol REAL,
        asset_sharpe REAL,
        asset_mdd REAL,
        asset_mdd_len REAL,
        asset_var REAL,
        asset_c_var REAL,
        asset_semidev REAL,
        asset_downside_beta REAL
    )
    """)
    conn.commit()
    conn.close()

def save_portfolio_history(portfolio, strategy):
    init_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    timestamp = datetime.now()

    records = []
    for pos_key, pos in portfolio.positions.items():
        weight = portfolio.weights.get(pos_key, 0.0)

        record = (
            timestamp,
            portfolio.name,
            strategy,
            portfolio.DSBetaFactor,
            portfolio.CVaRFactor,
            portfolio.SemiDevFactor,
            portfolio.HistoricalMDDFactor,
            portfolio.FinalRiskFactor,
            portfolio.metrics.AnnLogRet,
            portfolio.metrics.Vol,
            portfolio.metrics.Sharpe,
            portfolio.metrics.MDD,
            portfolio.metrics.MDDLen,
            portfolio.metrics.VaR,
            portfolio.metrics.C_VaR,
            portfolio.metrics.SemiDev,
            portfolio.metrics.DownsideBeta,
            pos.assetName,
            weight,
            pos.conviction,
            pos.TP,
            pos.TPProba,
            pos.SP,
            pos.SPProba,
            pos.expectedReturn,
            pos.targetDate.strftime("%Y-%m-%d"),
            pos.minWeight,
            pos.maxWeight,
            pos.metrics.AnnLogRet,
            pos.metrics.Vol,
            pos.metrics.Sharpe,
            pos.metrics.MDD,
            pos.metrics.MDDLen,
            pos.metrics.VaR,
            pos.metrics.C_VaR,
            pos.metrics.SemiDev,
            pos.metrics.DownsideBeta
        )
        records.append(record)

    cursor.executemany("""
    INSERT INTO portfolio_history (
        timestamp, port_name, strategy, port_ds_beta_factor, port_cvar_factor,
        port_semidev_factor, port_hist_mdd_factor, port_final_risk_factor,
        port_ann_log_ret, port_vol, port_sharpe, port_mdd, port_mdd_len, port_var,
        port_c_var, port_semidev, port_downside_beta, asset_name, asset_weight,
        conviction, tp, tp_proba, sp, sp_proba, expected_return, target_date,
        min_weight, max_weight, asset_ann_log_ret, asset_vol, asset_sharpe,
        asset_mdd, asset_mdd_len, asset_var, asset_c_var, asset_semidev,
        asset_downside_beta
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    conn.commit()
    conn.close()

def get_history_df():
    if not os.path.exists(DB_NAME):
        return pd.DataFrame()
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM portfolio_history", conn)
    conn.close()
    return df
