from src.utils import RAIZ, carregar_yaml, salvar_csv
import pandas as pd
import numpy as np

cfg = carregar_yaml(RAIZ / "config/config.yaml")
paths = cfg["paths"]

def carregar_pesos_planilha(file_path, file_sheet):
    df = pd.read_excel(
        file_path,
        sheet_name= file_sheet["aba_pesos"],
        skiprows= file_sheet["pesos_skiprows"],
        nrows= file_sheet["pesos_nrows"],
        usecols= file_sheet["pesos_colunas"]
    )
    return df

portfolios = carregar_pesos_planilha(RAIZ / paths["planilha_modelo"], cfg["planilha"])
portfolios = portfolios.set_index("Ativo")
ajuste_ipca = pd.read_excel(RAIZ / paths["planilha_modelo"], sheet_name = cfg["planilha"]["aba_ipca"], usecols="B:E").fillna(0)
ajuste_ipca = ajuste_ipca.set_index("perfis")


resultado = ajuste_ipca.mul(portfolios.loc["IPCA+"], axis=0)
W  = portfolios.copy()
W = pd.concat([W.drop(index="IPCA+"), resultado.T])

salvar_csv(W, paths["portfolios_out"])
