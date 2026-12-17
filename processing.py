from utils import carregar_config, calcular_metricas
import yaml
import numpy as np
import pandas as pd

# 1. Carrega o YAML
cfg = carregar_config("config/config.yaml")

# 2. Lê os retornos e aplica o De-Para (mantendo colunas não mapeadas)
df = pd.read_csv(cfg["paths"]["retornos_raw"], index_col=0).dropna()
rets = df.rename(columns=cfg["depara_economatica_classe"])

# 3. Calcula métricas, covariância e correlação
metricas = calcular_metricas(rets)
cov_matrix = rets.cov()          # mensal (use * 12 se quiser anualizada)
corr_matrix = rets.corr()

# 4. Salva os resultados
metricas.to_csv(cfg["paths"]["metricas_out"])
cov_matrix.to_csv(cfg["paths"]["cov_out"])
corr_matrix.to_csv(cfg["paths"]["corr_out"])

# Analise Janelas Rolantes
aux = (df.rolling(window=12).sum().apply(np.exp)-1).describe().T
aux.to_csv("data/silver/analise_retorno_janelas_rolantes.csv")

# Analise metricas por periodo
periodos = [-12, -36, -60, -120] # 1,3,5 e 10 anos
texto = ["1anos", "3anos", "5anos", "10anos"]
for periodo, tipo in zip(periodos,texto):
    dataset = df.iloc[periodo:, :]
    resp = calcular_metricas(dataset)
    resp.T.to_csv(f"data/silver/retornos_periodo_{tipo}.csv")
