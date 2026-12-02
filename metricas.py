import numpy as np
import pandas as pd


def cumulative_returns(returns):
    """Índice acumulado (base 1) a partir de log returns."""
    return np.exp(returns.cumsum())


def total_return(returns):
    """Retorno total do período (por coluna, se for DataFrame)."""
    return np.exp(returns.sum()) - 1


def cagr(returns, periods_per_year: int = 252):
    """Retorno anualizado composto (usa só os períodos com dado de cada coluna)."""
    years = returns.count() / periods_per_year
    return np.exp(returns.sum() / years) - 1


def volatility(returns, periods_per_year: int = 252):
    """Volatilidade anualizada dos log returns."""
    return returns.std() * np.sqrt(periods_per_year)


def drawdown(returns):
    """Série de drawdown (queda em relação ao pico anterior)."""
    cum = cumulative_returns(returns)
    peak = cum.cummax()
    return cum / peak - 1


def max_drawdown(returns):
    """Maior drawdown do período (valor negativo)."""
    return drawdown(returns).min()

def assimetria(returns):
    """Maior drawdown do período (valor negativo)."""
    return returns.skew()

def cauda(returns):
    """Maior drawdown do período (valor negativo)."""
    return returns.kurtosis()

def summary(returns, periods_per_year: int = 252) -> pd.DataFrame:
    """Tabela com as métricas: linhas = métricas, colunas = ativos."""
    if isinstance(returns, pd.Series):
        returns = returns.to_frame(name=returns.name or "Ativo")

    return pd.DataFrame({
        "Retorno Total": total_return(returns),
        "CAGR": cagr(returns, periods_per_year),
        "Volatilidade": volatility(returns, periods_per_year),
        "Max Drawdown": max_drawdown(returns),
        "Assimetria": assimetria(returns),
        "Cauda": cauda(returns),

    }).T


if __name__ == "__main__":
    # Exemplo com log returns diários simulados de 3 ativos
    np.random.seed(42)
    df = pd.DataFrame(
        np.random.normal(0.0004, 0.01, (756, 3)),
        columns=["Ativo A", "Ativo B", "Ativo C"],
    )
    df.iloc[:100, 2] = np.nan  # ativo C começa depois

    print(summary(df).map("{:.2%}".format))
    print()
    print(summary(df["Ativo A"]).map("{:.2%}".format))