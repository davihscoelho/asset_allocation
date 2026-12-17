from pathlib import Path

import numpy as np
import pandas as pd
import yaml

# Raiz do projeto (pasta acima de src/). Os caminhos do config são relativos a ela.
RAIZ = Path(__file__).resolve().parents[1]

def carregar_yaml(caminho) -> dict:
    with open(caminho, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def salvar_csv(df: pd.DataFrame, caminho: str, **kwargs) -> None:
    """Salva um CSV com caminho relativo à raiz, criando a pasta se não existir."""
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destino, **kwargs)


def calcular_metricas(rets_simples: pd.DataFrame, nivel_confianca: float = 0.95) -> pd.DataFrame:
    """Calcula métricas de uma série de retornos SIMPLES mensais (uma coluna por ativo/carteira)."""
    cum_ret = (1 + rets_simples).cumprod()
    n_meses = len(rets_simples)

    retorno_total = cum_ret.iloc[-1] - 1
    cagr = cum_ret.iloc[-1] ** (12 / n_meses) - 1
    volatilidade = rets_simples.std() * np.sqrt(12)
    max_drawdown = (cum_ret / cum_ret.cummax() - 1).min()

    # VaR/CVaR históricos: perda mensal que não é superada em (1 - nivel_confianca) dos meses
    var = rets_simples.quantile(1 - nivel_confianca)
    cvar = rets_simples[rets_simples.le(var)].mean()
    pct = int(nivel_confianca * 100)

    return pd.DataFrame({
        "Retorno Total": retorno_total,
        "CAGR": cagr,
        "Volatilidade": volatilidade,
        "Max Drawdown": max_drawdown,
        "Assimetria": rets_simples.skew(),
        "Cauda": rets_simples.kurt(),
        f"VaR {pct}%": var,
        f"CVaR {pct}%": cvar,
    })


def criar_alter_sintetico(rets: pd.DataFrame, ativo_vol: str, ret_anual: float, seed: int = 42) -> pd.Series:
    """Gera a série mensal de log-retornos do ALTER com correlação zero com os demais ativos.

    - Volatilidade igual à do ativo_vol (ex.: FII).
    - Retorno médio ajustado para o CAGR alvo (ret_anual).
    - Correlação zero: o ruído é projetado para fora do espaço gerado pelos ativos
      (resíduo de regressão linear), então fica ortogonal a todas as colunas de `rets`.
    """
    rng = np.random.default_rng(seed)
    ruido = rng.normal(size=len(rets))

    X = np.column_stack([np.ones(len(rets)), rets.values])
    residuo = ruido - X @ np.linalg.lstsq(X, ruido, rcond=None)[0]

    vol_mensal = rets[ativo_vol].std()
    media_log_mensal = np.log(1 + ret_anual) / 12
    alter = (residuo / residuo.std(ddof=1)) * vol_mensal + media_log_mensal
    return pd.Series(alter, index=rets.index, name="ALTER")


def carregar_pesos_planilha(caminho_excel, planilha: dict) -> pd.DataFrame:
    """Lê a alocação estratégica por ativo (Q10..Q50) da planilha modelo.

    Abre o IPCA+ em IPCA_CURTO / IPCA_MEDIO / IPCA_LONGO usando a aba auxiliar.
    Devolve DataFrame: índice = classes do modelo, colunas = perfis.
    """
    W = pd.read_excel(
        caminho_excel,
        sheet_name=planilha["aba_pesos"],
        skiprows=planilha["pesos_skiprows"],
        nrows=planilha["pesos_nrows"],
        usecols=planilha["pesos_colunas"],
        index_col=0,
    ).astype(float)

    # Abertura do IPCA+ por perfil (aba auxiliar): linhas = perfis, colunas = sub-índices
    aux = pd.read_excel(caminho_excel, sheet_name=planilha["aba_ipca"]).dropna(how="all", axis=1)
    aux["perfis"] = aux["perfis"].str.upper()
    aux = aux.set_index("perfis").fillna(0)
    aux.columns = aux.columns.str.upper()

    # Troca a linha IPCA+ pelas três linhas abertas
    peso_ipca = W.loc["IPCA+"]
    W = W.drop(index="IPCA+")
    for classe in aux.columns:
        W.loc[classe] = peso_ipca * aux[classe]

    # Cada perfil precisa somar 100%, senão as métricas saem distorcidas
    if not np.allclose(W.sum(), 1):
        raise ValueError(f"Pesos por perfil não somam 100%: {W.sum().round(6).to_dict()}")

    return W

def janelas_rolantes(rets): 
    # Analise Janelas Rolantes
    aux = (rets.rolling(window=12).sum().apply(np.exp)-1).describe().T
    return aux
    #aux.to_csv("data/silver/analise_retorno_janelas_rolantes.csv")
