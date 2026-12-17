São 4 perguntas 

1. Racional economico dos pesos. Como atribuir os pesos as classes? 
   * Racional economico: HRP, lógica tobias, planilha exemplo.
   * salvo em arquivo.md

2. Backtesting e Performance: Merton: Carrego + ruido + evento_stress
   a) como criar uma serie para o comportamento do ativo com IPCA+12, vol de 10%, sujeito a choques de default?
   b) como simular forward: Teste Out-of-Sample
   c) Como simular o backtesting? 
      i) Aplicando o peso de alternativos em FII
      ii) Colocando a serie sintetica 

3. Como cada portfolio reage aos fatores de risco? 
    * Candidatos: juro nominal (curto e longo), juro real(curto e longo), bolsa e cambio
    * Juro curto: 2 anos
    * Juro longo: 10 anos
    * Bolsa: ERP damodaran ou P/L historico
    * Cambio: ptax

4. O que diferencia os perfis? 
   * Observando a vol
   * Observando os Betas aos fatores de risco

5. Aplicativo de Simulação

# portfolios = {
#     "Q10": 
#         {
#             "CASH": 0.30,
#             "POS": 0.30,
#             "PRE": 0.10,
#             "IPCA_CURTO": 0.10,
#             "IPCA_MEDIO": 0,
#             "IPCA_LONGO": 0,
#             "RVBR": 0,
#             "FII": 0,
#             "RFUS": 0,
#             "RVUS": 0,
#             "ALTER": 0
#         },    
# }

