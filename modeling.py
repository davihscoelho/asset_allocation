import yaml
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from utils import carregar_config, calcular_metricas


# Carregar retornos
cfg = carregar_config("config/config.yaml")
df = pd.read_csv(cfg["paths"]["retornos_raw"], index_col=0).dropna()
rets = df.rename(columns=cfg["depara_economatica_classe"])

# Carregar portfolios
with open("config/portfolios.yaml", "r", encoding="utf-8") as f:
    portfolios = yaml.safe_load(f)

W = pd.DataFrame(portfolios).reindex(rets.columns).fillna(0)

ret_portfolios = rets @ W

calcular_metricas(ret_portfolios)
# for name in W.columns:
#     w = W[name].values
#     var_p = w.T @ Sigma @ w          # Portfolio variance
#     std_monthly[name] = np.sqrt(var_p).round(4)
#     std_annual[name] = np.sqrt(var_p * 12).round(4)

# weighted_metrics = W.T @ metricas.reindex(W.index)
# w