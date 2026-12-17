import pandas as pd
import numpy as np
from src.utils import RAIZ, salvar_csv, carregar_yaml, calcular_metricas


# carregar config
cfg = carregar_yaml(RAIZ / "config/config.yaml")
paths = cfg["paths"]

# Carregar portfolios
W = pd.read_csv(paths["portfolios_out"])
W = W.set_index("Unnamed: 0")

# Carregar retornos
rets = pd.read_csv(paths["retornos"])
rets = rets.rename(columns = cfg["depara"])
rets = rets.set_index("data")
rets = np.exp(rets) -1 

# Carregar metricas sumarizadas
rets_summary = pd.read_csv(paths["metricas_ativos_out"])
rets_summary = rets_summary.set_index("Unnamed: 0")

corr_matrix = pd.read_csv(paths["corr_out"])
corr_matrix = corr_matrix.set_index('Unnamed: 0')

# Ajuste para classe Alternativo
rng = np.random.default_rng(42)
rets_summary.loc["ALTER", "Volatilidade"] = rets_summary.loc["FII", "Volatilidade"]
numero = rng.uniform(-0.05, 0.05, size = len(corr_matrix["ALTER"]))
corr_matrix["ALTER"] = numero
corr_matrix.loc["ALTER", "ALTER"] = 1

# Calcular metricas portfolio 
W_alinhado = W.reindex(rets.columns).fillna(0)
ret_portfolios = rets @ W_alinhado
port_metrics = calcular_metricas(ret_portfolios)

# Ajustar volatildiade portfolio considerando Alter
sigma = np.outer(rets_summary["Volatilidade"], rets_summary["Volatilidade"]) * corr_matrix

sigma = sigma.reindex(index=W_alinhado.index, columns=W_alinhado.index).fillna(0)

#### Variância de cada portfólio: diag(W' Σ W); volatilidade = raiz quadrada
var_portfolios = W_alinhado.T @ sigma @ W_alinhado
vol_portfolios = pd.Series(np.sqrt(np.diag(var_portfolios.values)), index=W_alinhado.columns)

port_metrics["Volatilidade"] = vol_portfolios

# Pegar metricas atuais e juntar com as metricas portfolio
new_df = pd.concat([rets_summary.loc[W.index], port_metrics])

salvar_csv(new_df, paths["metricas_out"])

