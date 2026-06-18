import numpy as np
import pandas as pd
from scipy.optimize import minimize

def get_cov_matrix(portfolio):
    # In a real app, calculate from historical prices in pos.assetData
    # Here we mock a covariance matrix
    assets = list(portfolio.positions.keys())
    n = len(assets)
    # create a random positive semi-definite matrix
    np.random.seed(42)
    A = np.random.rand(n, n)
    cov_matrix = np.dot(A, A.transpose()) * 0.01 # scale it down
    return pd.DataFrame(cov_matrix, index=assets, columns=assets)

def optimize_portfolio(portfolio, strategy):
    assets = list(portfolio.positions.keys())
    n_assets = len(assets)

    # Extract bounds
    bounds = tuple((portfolio.positions[asset].minWeight, portfolio.positions[asset].maxWeight) for asset in assets)

    # Extract expected returns
    er = np.array([portfolio.positions[asset].expectedReturn for asset in assets])

    # Covariance matrix
    cov_matrix = get_cov_matrix(portfolio)

    # Initial guess (Equal weight)
    init_guess = np.repeat(1 / n_assets, n_assets)

    # Constraints: sum of weights = 1
    constraints = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1})

    if strategy == "EQUAL WEIGHT":
        weights = np.repeat(1 / n_assets, n_assets)

    elif strategy == "CUSTOM":
        total_conviction = sum(portfolio.positions[a].conviction for a in assets)
        if total_conviction > 0:
            weights = np.array([portfolio.positions[a].conviction / total_conviction for a in assets])
        else:
            weights = np.repeat(1 / n_assets, n_assets)

    elif strategy == "ER/VOL":
        er_vol_ratios = []
        for a in assets:
            vol = portfolio.positions[a].metrics.Vol
            er_vol_ratios.append(portfolio.positions[a].expectedReturn / vol if vol > 0 else 0)

        total_ratio = sum(er_vol_ratios)
        if total_ratio > 0:
            weights = np.array([ratio / total_ratio for ratio in er_vol_ratios])
        else:
            weights = np.repeat(1 / n_assets, n_assets)

    elif strategy == "MEAN":
        # Assume MEAN takes predefined weights and normalizes them
        weights = np.array([portfolio.weights.get(a, 0) for a in assets])
        total_sum = np.sum(weights)
        if total_sum > 0:
            weights = weights / total_sum
        else:
            weights = np.repeat(1 / n_assets, n_assets)

    elif strategy == "SHARPE":
        # Maximize Sharpe = Maximize Return / Volatility = Minimize Volatility / Return
        def neg_sharpe(w):
            port_return = np.dot(w, er)
            port_vol = np.sqrt(np.dot(w.T, np.dot(cov_matrix, w)))
            if port_return > 0:
                return -port_return / port_vol # Standard
            else:
                return port_vol # if negative return, minimize vol

        result = minimize(neg_sharpe, init_guess, method='SLSQP', bounds=bounds, constraints=constraints)
        weights = result.x if result.success else init_guess

    elif strategy == "MIN VAR":
        # Minimize Variance
        def port_variance(w):
            return np.dot(w.T, np.dot(cov_matrix, w))

        result = minimize(port_variance, init_guess, method='SLSQP', bounds=bounds, constraints=constraints)
        weights = result.x if result.success else init_guess

    elif strategy == "KELLY":
        # Simplified Kelly: ER / Var
        def neg_kelly(w):
            port_return = np.dot(w, er)
            port_var = np.dot(w.T, np.dot(cov_matrix, w))
            return -port_return / port_var if port_var > 0 else 0

        result = minimize(neg_kelly, init_guess, method='SLSQP', bounds=bounds, constraints=constraints)
        weights = result.x if result.success else init_guess

    elif strategy == "ERC UNCSTRD":
        # Equal Risk Contribution
        def risk_budget_objective(w):
            port_var = np.dot(w.T, np.dot(cov_matrix, w))
            marginal_risk = np.dot(cov_matrix, w)
            risk_contribution = w * marginal_risk / port_var
            # Target is equal risk contribution: 1/n
            target = 1 / n_assets
            return np.sum(np.square(risk_contribution - target))

        # ERC is unconstrained, but we'll still keep the sum to 1
        result = minimize(risk_budget_objective, init_guess, method='SLSQP', constraints=constraints)
        weights = result.x if result.success else init_guess

    else:
        # Default
        weights = np.repeat(1 / n_assets, n_assets)

    # Clean up floating point inaccuracies
    weights = np.round(weights, 4)
    weights = weights / np.sum(weights)

    # Update portfolio weights
    for idx, asset in enumerate(assets):
        portfolio.weights[asset] = weights[idx]

    return portfolio
