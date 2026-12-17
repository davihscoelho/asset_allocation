import numpy as np
import pandas as pd
import yaml 
from src.utils import RAIZ, calcular_metricas, carregar_yaml, salvar_csv, janelas_rolantes

# Períodos finais para as métricas: (meses a partir do fim, rótulo do arquivo)
PERIODOS = [(-12, "1anos"), (-36, "3anos"), (-60, "5anos"), (-120, "10anos")]

cfg = carregar_yaml(RAIZ / "config/config.yaml")
paths = cfg["paths"]

# Carregar Deparas
rets = pd.read_csv(RAIZ / paths["retornos"])
rets = rets.rename(columns=cfg["depara"])

rets.set_index("data", inplace=True)
# Métricas usam retorno simples; covariância e correlação usam log-retornos
salvar_csv(calcular_metricas(np.exp(rets) - 1), paths["metricas_ativos_out"])
salvar_csv(rets.cov(), paths["cov_out"])
salvar_csv(rets.corr(), paths["corr_out"])
salvar_csv(janelas_rolantes(rets), paths["janelas_out"])

for meses, rotulo in PERIODOS:
    periodo = np.exp(rets.iloc[meses:]) - 1
    salvar_csv(calcular_metricas(periodo).T, paths["periodos_out"].format(rotulo))
