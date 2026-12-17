import pandas as pd
import numpy as np
import yaml 
from src.utils import RAIZ, carregar_yaml, salvar_csv

cfg = carregar_yaml(RAIZ / "config/config.yaml")
paths = cfg["paths"]

def ler_precos(df):
    # Organize as datas: para cada mes atribua o periodo
    pt_months = {
        'Jan': '01', 'Fev': '02', 'Mar': '03', 'Abr': '04',
        'Mai': '05', 'Jun': '06', 'Jul': '07', 'Ago': '08',
        'Set': '09', 'Out': '10', 'Nov': '11', 'Dez': '12'
    }

    df['Data'] = pd.to_datetime(
        df['Data'].replace(pt_months, regex=True),
        format='%m-%Y'
    )
    ## start_date = "Dec-2010"
    ## end_date = "Nov-2026"
    ## p = pd.period_range(start_date, end_date, freq="M")
    ## df.index = p

    # Organize as colunas: extraia o ultimo nome do texto das colunas
    df['Ativo'] = df['Ativo'].str.replace(r'<.*?>', '', regex=True)
    df.columns = ["ativo", "data", "preco"]
    ## novas_colunas = [col.split('|')[-1].strip() if '|' in col else col for col in df.columns]
    ## df.columns = novas_colunas
    ## df = df.iloc[:,2:]

    # Reshape
    df = df.pivot(
            index= "data",
            columns="ativo",
            values="preco"
    ).reset_index()

    df.set_index("data", inplace=True)

    # Substitua o texto e atribua ao Null ~ last value propagation 
    df = df.replace("-", np.nan)
    df = df.ffill()

    # Atribua float as colunas
    df = df.astype(float)
    return df
    # # Agora calcule o retorno
    # r = np.log(df / df.shift(1))

precos = ler_precos(pd.read_csv(RAIZ / paths["indices_raw"]))
rets = np.log(precos / precos.shift(1)) # log retornos
salvar_csv(rets, paths["retornos"])

