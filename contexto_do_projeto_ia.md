# Contexto do Projeto: Asset Allocation (SAA — Modelo 3 Potes)

Este documento descreve a arquitetura, as regras de negócio, as premissas matemáticas, o código de referência e o plano de ação imediato do projeto `asset_allocation`. Use-o como guia principal para organizar, simplificar e executar a refatoração do repositório.

---

## 1. Objetivo do Projeto

Construir um pipeline simples, auditável e reproduzível em Python para:

1. Tratar séries históricas mensais exportadas da Economatica (`indices_aa.csv` → `retornos.csv`).
2. Calcular métricas de risco e retorno por classe de ativo e gerar matrizes de covariância e correlação.
3. Ler a alocação estratégica (pesos dos perfis `Q10` a `Q50`) a partir da planilha modelo (`docs/alocacao_2_potes_opcoes_1_e_2.xlsx`).
4. Injetar a classe sintética de **Alternativos (`ALTER`)** com propriedades estatísticas controladas.
5. Calcular a série histórica e as métricas consolidadas dos portfólios (`Q10` a `Q50`) para alimentar relatórios e BI.

---

## 2. Metodologia de Alocação (SAA — 3 Potes)

* **Arquitetura adotada:** Modelo de **3 Potes** (`2_Alocacao_Op1_3Potes` na planilha modelo):
  * **Pote A (Liquidez):** `caixa` (`CASH`)
  * **Pote B (Juros / Carrego):** `carrego` (`POS`, `PRE`, `IPCA+`)
  * **Pote C (Crescimento):** `bolsa` (`RVBR`, `FII`), `offshore` (`RVUS`, `RFUS`), `alter` (`ALTER`)
* **Perfis de risco:** `Q10`, `Q20`, `Q30`, `Q40`, `Q50`.
* **Fonte da verdade para os pesos:** Tabela 4 da aba `2_Alocacao_Op1_3Potes` (`skiprows=31`, `nrows=9`, `usecols="A:F"`).

### Regra especial de abertura do `IPCA+` por perfil

Na planilha modelo, o peso consolidado de `IPCA+` deve ser aberto em 3 sub-índices (`IPCA_CURTO`, `IPCA_MEDIO`, `IPCA_LONGO`) conforme a aba `auxiliar`:

* **Q10:** 100% `IPCA_CURTO` (IMA-B 5)
* **Q20:** 70% `IPCA_CURTO` / 30% `IPCA_MEDIO` (IMA-B)
* **Q30:** 100% `IPCA_MEDIO`
* **Q40:** 50% `IPCA_MEDIO` / 50% `IPCA_LONGO` (IMA-B 5+)
* **Q50:** 100% `IPCA_LONGO`

---

## 3. Regras Matemáticas e Cuidados Obrigatórios

### A. Log-retornos vs. Retornos Simples

Os arquivos de retornos mensais em `data/silver/retornos.csv` estão em **log-retornos**. Atenção rigorosa às conversões:

* **Acúmulo no tempo (por ativo):** log-retornos são aditivos → usar `cum_ret = np.exp(log_rets.cumsum())` (NUNCA `(1 + log_rets).cumprod()`).
* **Combinação de ativos em carteira (cross-section):** log-retornos **não** são aditivos entre ativos → converter para retorno simples antes de multiplicar pela matriz de pesos `W`:
  ```python
  rets_simples = np.exp(log_rets) - 1
  ret_portfolios = rets_simples @ W_alinhado
  ```
* **Métricas não-lineares (`Retorno Total`, `CAGR`, `Max Drawdown`, `Assimetria`, `Cauda`, `VaR`, `CVaR`):** devem ser calculadas sempre sobre a série histórica da carteira (`ret_portfolios`), nunca como média ponderada (`W.T @ metricas`).
* **Volatilidade anualizada:** `rets.std() * np.sqrt(12)` (ou $\sqrt{w^T \Sigma_{\text{anual}} w}$ via matriz de covariância).
* **VaR e CVaR históricos (padrão 95%, mensal, em retorno simples):**
  ```python
  var = rets_simples.quantile(1 - nivel_confianca)
  cvar = rets_simples[rets_simples.le(var)].mean()
  ```

### B. Injeção da classe `ALTER` (Alternativos Sintético)

Não existe série histórica de mercado adequada para `ALTER` (`IPCA+12` histórico não reflete a volatilidade nem a descorrelação desejada). Portanto, `ALTER` é injetado sinteticamente com:

* **Volatilidade:** igual à do `FII` (`IFIX`).
* **Correlação:** `0.0` com todos os demais ativos do modelo (via projeção ortogonal / resíduo de regressão linear `np.linalg.lstsq` sobre ruído normal com `seed` fixa).
* **Retorno alvo (CAGR):** `17% a.a.` (configurável via YAML).
* **Na matriz de covariância ex-ante:** covariâncias cruzadas = `0.0` e variância na diagonal = `vol_fii ** 2`.

---

## 4. De-Para Economatica → Classes do Modelo

Usar `.rename(columns=depara)` (e não `.map()`) para não gerar `NaN` em colunas não mapeadas:

| Economatica | Classe |
| :--- | :--- |
| `CDI Acumulado` | `CASH` |
| `IDA DI` | `POS` |
| `IRF-M` | `PRE` |
| `IMA-B` | `IPCA_MEDIO` |
| `IMA-B 5` | `IPCA_CURTO` |
| `IMA-B 5+` | `IPCA_LONGO` |
| `IDIV` | `RVBR` |
| `IFIX` | `FII` |
| `RFUS` | `RFUS` |
| `S&PREAL` | `RVUS` |

---

## 5. Estrutura de Pastas Alvo (Refatoração)

O projeto atual possui scripts soltos na raiz (`preparar_dados.py`, `processing.py`, `modeling.py`, `rascunho2.py`) e 3 arquivos YAML em `config/`. O objetivo é consolidar para uma estrutura enxuta e linear:

```text
asset_allocation/
├── config/
│   └── config.yaml          # Único YAML: paths, depara, parâmetros da planilha e do ALTER
├── data/
│   ├── raw/                 # Dados brutos da Economatica (indices_aa.csv)
│   ├── silver/              # retornos.csv, cov_matrix.csv, corr_matrix.csv, metricas_selecao.csv
│   └── gold/                # metricas_portfolios.csv e janelas rolantes (saída final pro BI)
├── src/
│   ├── 01_preparar_dados.py # raw -> silver (limpeza, de-para, log-retornos, métricas por ativo)
│   ├── 02_portfolios.py     # silver + planilha -> ALTER sintético, pesos (com IPCA+ aberto), métricas dos portfólios
│   └── utils.py             # Funções puras e reutilizáveis (ex: calcular_metricas, criar_alter_sintetico)
├── docs/                    # Planilhas modelo (alocacao_2_potes_opcoes_1_e_2.xlsx), BI, textos
├── figures/                 # Gráficos exportados
└── _archive/                # Rascunhos antigos (rascunho2.py, rascunho_aux.xlsx, YAMLs antigos)
```

---

## 6. Diretrizes de Código para a IA

* **Simplicidade acima de tudo:** o usuário achou o código de referência abaixo complexo demais para manter no dia a dia. Quebre em blocos bem legíveis, com nomes claros e comentários curtos explicando o *porquê* de cada etapa.
* **Configuração centralizada:** caminhos de arquivos, de-para e parâmetros do `ALTER` ficam em `config/config.yaml`; pesos estratégicos vêm da planilha modelo em `docs/`.
* **Reprodutibilidade:** manter `seed` fixa na geração do `ALTER` sintético e alinhar sempre os índices/colunas antes de operações matriciais (`W.reindex(rets.columns).fillna(0)`).
* **Não deletar arquivos antigos:** mover rascunhos e scripts substituídos para `_archive/`.

---

## 7. Código de Referência (Lógica Validada — Simplificar e Integrar)

O código abaixo contém a lógica matemática validada para o passo 2 (`src/02_portfolios.py`). **Não use ele como está em um arquivo monolítico** — simplifique, separe as funções auxiliares em `src/utils.py` e integre com o que já existe no repositório:

```python
import yaml
import numpy as np
import pandas as pd


def carregar_yaml(caminho: str) -> dict:
    with open(caminho, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def criar_alter_sintetico(rets: pd.DataFrame, ativo_vol: str, ret_anual: float, seed: int = 42) -> pd.Series:
    """Gera série mensal de log-retornos com corr = 0, vol = ativo_vol e CAGR = ret_anual."""
    rng = np.random.default_rng(seed)
    ruido = rng.normal(size=len(rets))

    # Remove qualquer correlação com os ativos existentes (projeção ortogonal)
    X = np.column_stack([np.ones(len(rets)), rets.values])
    residuo = ruido - X @ np.linalg.lstsq(X, ruido, rcond=None)[0]

    # Ajusta exatamente para a volatilidade do FII e o retorno alvo
    vol_mensal = rets[ativo_vol].std()
    media_log_mensal = np.log(1 + ret_anual) / 12
    alter = (residuo / residuo.std(ddof=1)) * vol_mensal + media_log_mensal
    return pd.Series(alter, index=rets.index, name="ALTER")


def carregar_pesos_planilha(caminho_excel: str, aba_pesos: str, aba_ipca: str) -> pd.DataFrame:
    """Lê a Tabela 4 da planilha modelo e abre IPCA+ usando a aba auxiliar."""
    W = pd.read_excel(
        caminho_excel, sheet_name=aba_pesos,
        skiprows=31, nrows=9, usecols="A:F", index_col=0
    ).astype(float)

    # Lê a abertura de IPCA+ por perfil da aba 'auxiliar'
    aux = pd.read_excel(caminho_excel, sheet_name=aba_ipca).dropna(how="all", axis=1)
    aux["perfis"] = aux["perfis"].str.upper()
    aux = aux.set_index("perfis").fillna(0)
    aux.columns = aux.columns.str.upper()  # IPCA_CURTO, IPCA_MEDIO, IPCA_LONGO

    # Substitui a linha IPCA+ pelas 3 linhas abertas
    peso_ipca = W.loc["IPCA+"]
    W = W.drop(index="IPCA+")
    for col in aux.columns:
        W.loc[col] = peso_ipca * aux[col]

    return W


def calcular_metricas(rets_simples: pd.DataFrame, nivel_confianca: float = 0.95) -> pd.DataFrame:
    """Calcula métricas dos portfólios a partir de retornos simples mensais."""
    cum_ret = (1 + rets_simples).cumprod()
    n_meses = len(rets_simples)

    retorno_total = cum_ret.iloc[-1] - 1
    cagr = cum_ret.iloc[-1] ** (12 / n_meses) - 1
    vol = rets_simples.std() * np.sqrt(12)
    max_dd = (cum_ret / cum_ret.cummax() - 1).min()

    var = rets_simples.quantile(1 - nivel_confianca)
    cvar = rets_simples[rets_simples.le(var)].mean()
    pct = int(nivel_confianca * 100)

    return pd.DataFrame({
        "Retorno Total": retorno_total,
        "CAGR": cagr,
        "Volatilidade": vol,
        "Max Drawdown": max_dd,
        "Assimetria": rets_simples.skew(),
        "Cauda": rets_simples.kurt(),
        f"VaR {pct}%": var,
        f"CVaR {pct}%": cvar,
    })


def main():
    cfg = carregar_yaml("config/config.yaml")

    # 1. Carregar retornos (log-retornos) e aplicar De-Para
    rets = pd.read_csv(cfg["paths"]["retornos"], index_col=0).dropna()
    rets = rets.rename(columns=cfg["depara"])
    ativos_modelo = [a for a in cfg["depara"].values() if a in rets.columns]
    rets = rets[ativos_modelo].copy()

    # 2. Injetar ALTER sintético (corr = 0, vol = FII, CAGR = 17%)
    alt_cfg = cfg["alter_sintetico"]
    rets["ALTER"] = criar_alter_sintetico(
        rets, alt_cfg["ativo_vol_ref"], alt_cfg["retorno_anual"], alt_cfg["seed"]
    )

    # 3. Carregar pesos dos portfólios da planilha modelo
    W = carregar_pesos_planilha(
        cfg["paths"]["planilha_modelo"],
        cfg["planilha"]["aba_pesos"],
        cfg["planilha"]["aba_ipca"],
    )

    # 4. Produto pesos x retornos (convertendo log-retorno -> retorno simples antes)
    rets_simples = np.exp(rets) - 1
    W_alinhado = W.reindex(rets_simples.columns).fillna(0)
    ret_portfolios = rets_simples @ W_alinhado

    # 5. Calcular e salvar métricas
    metricas = calcular_metricas(ret_portfolios)
    metricas.to_csv(cfg["paths"]["metricas_out"])
    print(metricas.round(4))


if __name__ == "__main__":
    main()
```

---

## 8. Plano de Ação Imediato (O que a IA deve fazer agora)

Execute as etapas abaixo em ordem, confirmando com o usuário antes de mover ou sobrescrever arquivos importantes:

1. **Auditar os scripts atuais do repositório:** ler `preparar_dados.py`, `processing.py`, `modeling.py`, `utils.py` e os arquivos em `config/` para identificar o que já funciona e o que está duplicado.
2. **Organizar a estrutura de pastas:** criar `src/`, `data/raw/`, `data/gold/` e `_archive/`. Mover rascunhos (`rascunho2.py`, `data/rascunho_aux.xlsx`, YAMLs obsoletos) para `_archive/` sem deletar nada.
3. **Consolidar `config/config.yaml`:** unificar caminhos (`paths`), `depara`, abas da planilha e parâmetros do `alter_sintetico` em um único YAML limpo.
4. **Refatorar e simplificar o código em 3 arquivos enxutos:**
   * `src/utils.py`: colocar as funções puras (`carregar_yaml`, `calcular_metricas`, `criar_alter_sintetico`, `carregar_pesos_planilha`), deixando o código o mais simples e bem comentado possível.
   * `src/01_preparar_dados.py`: consolidar o tratamento `raw -> silver` (que hoje está espalhado entre `preparar_dados.py` e `processing.py`).
   * `src/02_portfolios.py`: deixar apenas o fluxo principal super limpo em 5 passos (carregar retornos → injetar `ALTER` → ler pesos da planilha → multiplicar `rets_simples @ W` → salvar métricas em `data/gold/`).
5. **Executar e validar os resultados:** rodar `01_preparar_dados.py` e `02_portfolios.py` e conferir se as volatilidades anualizadas dos portfólios batem com a referência esperada (`Q10` ~1,18%, `Q20` ~2,12%, `Q30` ~3,51%, `Q40` ~4,40%, `Q50` ~5,69%).
