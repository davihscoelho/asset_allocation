import pandas as pd
import numpy as np
import yaml 


def carregar_config(caminho: str = "config/config.yaml") -> dict:
    with open(caminho, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def calcular_metricas(rets: pd.DataFrame) -> pd.DataFrame:
    """Calcula métricas anualizadas e de risco para cada coluna de retornos mensais."""
    cum_ret = np.exp(rets.cumsum())
    n_meses = len(rets)

    retorno_total = cum_ret.iloc[-1] - 1
    cagr = (1 + retorno_total) ** (12 / n_meses) - 1
    volatilidade = rets.std() * np.sqrt(12)
    max_drawdown = (cum_ret / cum_ret.cummax() - 1).min()
    
    rets_simples = np.exp(rets) - 1
    alpha = 0.05 # 95% de confiança
    var = rets_simples.quantile(alpha)
    cvar = rets_simples[rets_simples.le(var)].mean()
    pct = int(0.95 * 100)
    
    return pd.DataFrame({
        "Retorno Total": retorno_total,
        "CAGR": cagr,
        "Volatilidade": volatilidade,
        "Max Drawdown": max_drawdown,
        "Assimetria": rets.skew(),
        "Cauda": rets.kurt(),
        f"VaR {pct}%": var,
        f"CVaR {pct}%": cvar,
    })

