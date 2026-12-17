import numpy as np

teta = np.array([0.01, 0.20, 0.15])

corr = np.identity(3)
corr[2,-2], corr[1,-1]  = -.5, -0.5

matrix = np.outer(teta, teta)
matrix @ corr
