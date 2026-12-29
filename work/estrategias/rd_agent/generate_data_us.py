"""Genera los h5 que RD-Agent da al coder de factores (daily_pv_all.h5 / daily_pv_debug.h5).

Adaptado de rdagent/scenarios/qlib/experiment/factor_data_template/generate.py:
  - provider_uri -> ~/.qlib/qlib_data/us_data (el original usa cn_data)
  - universo -> sp500_liquid (292 nombres): con los 15.484 de us_data el h5 sería enorme
  - desde 2008-01-01 (el train empieza ahí) y debug 2018-2019 (como el original)

El original se lanza con QTDockerEnv (necesita Docker). Sin Docker, ejecuta este script a mano
con el Python del entorno de qlib, desde una carpeta de trabajo, y copia los h5 a las carpetas
que espera RD-Agent (ver README.md, paso 4).

Uso:
    cd <carpeta de trabajo> && <python de tu env qlib> /ruta/a/generate_data_us.py
"""
import qlib

qlib.init(provider_uri="~/.qlib/qlib_data/us_data", region="us")

from qlib.data import D

FIELDS = ["$open", "$close", "$high", "$low", "$volume", "$factor"]

instruments = D.instruments("sp500_liquid")
data = D.features(instruments, FIELDS, start_time="2008-01-01", freq="day")
data = data.swaplevel().sort_index()
data.to_hdf("./daily_pv_all.h5", key="data")
print("daily_pv_all.h5:", data.shape)

names = sorted(data.index.get_level_values("instrument").unique())[:100]
debug = D.features(names, FIELDS, start_time="2018-01-01", end_time="2019-12-31", freq="day")
debug = debug.swaplevel().sort_index()
debug.to_hdf("./daily_pv_debug.h5", key="data")
print("daily_pv_debug.h5:", debug.shape)
