from metricas import summary
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn

file_path = "data/silver/retornos.csv"
df = pd.read_csv(file_path)
df = df.set_index(df.iloc[:,0]).iloc[-120:,1:]
tipo = "10anos"

aux = (df.rolling(window=12).sum().apply(np.exp)-1).describe().T

# np.exp(returns.cumsum())

resp = summary(df, periods_per_year=12)
resp.T.to_csv(f"data/silver/retornos_periodo_{tipo}.csv")
aux.to_csv(("data/silver/analise_retorno_janelas_rolantes.csv"))


DEPARA_ECONOMATICA_CLASSE = {
    "CDI Acumulado": "CASH",
    "IDA DI": "POS",
    "IRF-M": "PRE",
    "IMA-B": "IPCA+",    
    "IDIV": "RVBR",
    "IFIX": "FII",
    "RFUS": "RFUS",
    "S&PREAL": "RVUS",
    "IPCA+12": "ALTER",
}

MACRO_CLASSE = {
    "CRÉDITO":["CASH", "POS", "PRE", "IPCA+"],
    "BOLSA": ["RVBR", "FII"],
    "OFFSHORE": ["RFUS", "RVUS"],
    "ALTERNATIVO": ["ALTER"]
}

# rets.columns = (
#     rets.columns
#     .map(DEPARA_ECONOMATICA_CLASSE)
#     .to_list()
# )