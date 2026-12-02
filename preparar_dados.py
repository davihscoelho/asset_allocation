import pandas as pd
import numpy as np 


# Leia o arquivo
data = "data/retorno_indices.csv"
df = pd.read_csv(data)

# Organize as datas: para cada mes atribua o periodo
start_date = "Dec-2010"
end_date = "Nov-2026"
p = pd.period_range(start_date, end_date, freq="M")
df.index = p

# Organize as colunas: extraia o ultimo nome do texto das colunas
novas_colunas = [col.split('|')[-1].strip() if '|' in col else col for col in df.columns]
df.columns = novas_colunas
df = df.iloc[:,2:]

# Substitua o texto e atribua ao Null ~ last value propagation 
df = df.replace("-", np.nan)
df = df.ffill()

# Atribua float as colunas
df = df.astype(float)

# Agora calcule o retorno
r = np.log(df / df.shift(1))

r.to_csv("data/silver/retornos.csv", index=True)
