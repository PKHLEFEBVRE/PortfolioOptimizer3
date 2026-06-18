import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class MetricsCalculator:
    def __init__(self):
        self.AnnLogRet = 0.05
        self.Vol = 0.15
        self.Sharpe = 0.33
        self.MDD = -0.20
        self.MDDLen = 30
        self.VaR = -0.05
        self.C_VaR = -0.07
        self.SemiDev = 0.10
        self.DownsideBeta = 1.0

class PositionCls:
    def __init__(self, asset_name, current_price):
        self.assetName = asset_name
        self.currentPrice = current_price
        self.metrics = MetricsCalculator()

        # Convictions Attributes
        self.conviction = 3.0
        self.TP = current_price * 1.10
        self.TPProba = 0.60
        self.SP = current_price * 0.90
        self.SPProba = 0.40
        self.expectedReturn = 0.05
        self.targetDate = datetime.now() + timedelta(days=365)
        self.minWeight = 0.0
        self.maxWeight = 0.20

        # historical data mock
        dates = pd.date_range(end=datetime.now(), periods=100)
        prices = np.random.normal(current_price, current_price * 0.01, 100)
        self.assetData = pd.DataFrame({'date': dates, 'price': prices})

    def computeExpectedReturn(self):
        self.expectedReturn = (self.TP * self.TPProba + self.SP * self.SPProba) / self.currentPrice - 1

class PortfolioCls:
    def __init__(self, name):
        self.name = name
        self.positions = {} # dictionary of string -> PositionCls
        self.weights = {} # dictionary of string -> float
        self.metrics = MetricsCalculator()

        # Factors
        self.DSBetaFactor = 1.0
        self.CVaRFactor = 1.0
        self.SemiDevFactor = 1.0
        self.HistoricalMDDFactor = 1.0
        self.FinalRiskFactor = 1.0

def get_portfolio():
    port = PortfolioCls("MyPortfolio")
    assets = {"AAPL": 150.0, "MSFT": 300.0, "GOOGL": 2800.0, "AMZN": 3400.0}
    for name, price in assets.items():
        pos = PositionCls(name, price)
        pos.computeExpectedReturn()
        port.positions[name] = pos
        port.weights[name] = 1.0 / len(assets)
    return port
