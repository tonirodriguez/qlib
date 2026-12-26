# Plan de Jubilación — cuatro estrategias comparadas y su lectura para 50.000 € a los 58 años

| Campo | Valor |
|---|---|
| Fecha | 2026-12-25; ampliado el 2026-12-26 con el glide path y la comparación común (§1, §3.6, §4) y con la comparación en euros (§3.7), la divisa (§3.8), `SHY` y la horquilla (§3.9) y la retirada en euros (§4) |
| Autor | QuantInvest Agent (para Toni Rodriguez) |
| Estado | **Borrador de análisis — no es asesoramiento financiero regulado** |
| Ámbito | `qlib/` — Cartera Permanente, 60/40, glide path y S&P 500; inversor particular a 9 años de la jubilación |
| Código | `work/estrategias/comparar_estrategias.py` (comparación común) · `work/estrategias/comparar_estrategias_eur.py` (la misma, en euros) · `work/estrategias/retirada_eur.py` (retirada en euros) · `work/estrategias/glide_path.py` · `work/estrategias/permanent_portfolio.py` · `work/estrategias/permanent_portfolio.ipynb` (notebook didáctico, con salidas y gráficos) |
| Datos | `~/.qlib/qlib_data/us_data` (EE. UU.) · `~/.qlib/qlib_data/eu_etf_data` (ETFs en euros, §3.7) · CPI, IPCA y tipo de cambio: FRED (ver §2) |
| Periodo | 2007-05-30 → 2026-12-15 (4.918 sesiones, 19,5 años) |

---

## 0. Resumen

**Comparación común** (50.000 USD, 9 años, 128 fechas de entrada; detalle en §3.6). Valores medianos:

| Estrategia | Nominal anual | Real anual | Capital nominal | Capital real |
|---|---:|---:|---:|---:|
| 100 % SPY | 13,44 % | 10,81 % | 155.607 USD | 125.901 USD |
| 60/40 fijo (bonos largos) | 9,08 % | 6,53 % | 109.284 USD | 88.349 USD |
| Glide path (bonos largos) | 7,98 % | 6,02 % | 99.767 USD | 84.621 USD |
| 60/40 fijo (letras del Tesoro) | 8,44 % | 6,09 % | 103.662 USD | 85.089 USD |
| Glide path (letras del Tesoro) | 7,48 % | 5,11 % | 95.726 USD | 78.296 USD |
| Cartera Permanente | 5,83 % | 3,79 % | 83.249 USD | 69.861 USD |

- **El glide path no dio más dinero.** Terminó por debajo del 60/40 fijo en el 98 % de las ventanas con bonos largos y en todas con letras del Tesoro.
- **Con bonos largos (`TLT`) tampoco protegió**: la caída máxima mediana fue la misma. Con letras del Tesoro (`BIL`) sí redujo la caída de los últimos tres años, en todas las ventanas, unos 3 puntos.
- **Conclusión**: el glide path es un seguro que se paga, no una mejora de rentabilidad. Solo tiene sentido si el dinero que sale de la bolsa va a renta fija **corta** o liquidez (§4).

**En euros, con ETFs UCITS** (50.000 EUR, 9 años, 98 fechas de entrada desde noviembre de 2009; detalle en §3.7). Valores medianos:

| Estrategia | Nominal anual | Real anual | Capital nominal | Capital real |
|---|---:|---:|---:|---:|
| 100 % bolsa mundial | 11,54 % | 9,42 % | 133.561 EUR | 112.465 EUR |
| 60/40 fijo (deuda euro, todos los plazos) | 7,57 % | 5,32 % | 96.425 EUR | 79.738 EUR |
| Glide path (deuda euro, todos los plazos) | 6,43 % | 4,31 % | 87.603 EUR | 73.082 EUR |
| 60/40 fijo (renta fija corta) | 7,22 % | 4,97 % | 93.615 EUR | 77.379 EUR |
| Glide path (renta fija corta) | 6,29 % | 4,01 % | 86.548 EUR | 71.203 EUR |
| Cartera Permanente | 6,10 % | 3,92 % | 85.230 EUR | 70.653 EUR |

- **Los euros no cambian la conclusión.** El glide path costó unos 7.000 EUR de mediana, y con renta fija corta redujo la caída de los tres últimos años en todas las ventanas, unos 3 puntos.
- **Un matiz**: con deuda pública euro de todos los plazos también protegió, aunque no siempre (74 % de las ventanas en ese tramo).
- **Cubrir la divisa habría dado menos** en todas las ventanas desde 2011 (§3.8). Buena parte se debe a que el dólar subió: no dice qué conviene en adelante.

**Retirada en euros, desde los 67** (100.000 EUR, retirada mensual ajustada por el IPCA; detalle en §4):

- **Lo que pasó desde 2008**: ninguna cartera se agotó en 19 años, ni retirando el 6 %.
- **Modelo prudente a 25 años** (bolsa al 4 % real, renta fija al 0 %): retirando el 3 % se agota el 1 % de las trayectorias o menos, en el 60/40 y el 40/60 con renta fija corta; con el 4 %, entre el 11 % y el 12 %; con el 5 %, entre el 38 % y el 55 %. Son resultados del modelo, no probabilidades reales.
- **Matiza lo que decía este plan**: el 4 % no es una cifra holgada. Para planificar 25 años, el 3 % es más prudente: unos 180-190 EUR brutos al mes, en euros de hoy, con las medianas de §3.7.

**Periodo completo** (2007-2026, 19,5 años; detalle en §3.1):

- Cartera Permanente (bandas 15-35 % + revisión anual): **6,67 % anual nominal / 4,03 % real**, volatilidad 7,5 %, Sharpe 0,90, caída máxima **−17 %**.
- 60/40 (SPY/TLT, rebalanceo anual, comisiones IBKR): **7,96 % anual**, volatilidad 10,9 %, Sharpe 0,76, caída máxima **−28 %**.
- 100 % SPY: **10,04 % anual / 7,31 % real**, volatilidad 19,7 %, Sharpe 0,58, caída máxima **−55 %**.
- Comisiones de IBKR: irrelevantes (~3 pb al año; 20 rebalanceos en 19,5 años).
- Para 50.000 € a 9 años de la jubilación, la referencia sigue siendo **un 60/40 en euros**, con glide path hacia renta fija corta solo si se acepta su coste (ver §4).
- **Fondos o ETFs**: con la fiscalidad española, los fondos traspasables ganan por poco: de 0 a unos 170 € vendiendo todo a los 67 y de unos 200 a 1.100 € retirando durante 20 años (medianas simuladas, §4). Los gastos pesan tanto o más.

---

## 1. Estrategias comparadas

### Cartera Permanente (Harry Browne, 1981)

| Pata | ETF | Para qué sirve |
|---|---|---|
| Acciones EE. UU. | `SPY` | Prosperidad |
| Bonos del Tesoro 20+ años | `TLT` | Deflación |
| Liquidez (letras del Tesoro) | `BIL` | Recesión |
| Oro | `GLD` | Inflación |

- Pesos objetivos 25 % cada una.
- Rebalanceo cuando una pata sale de la **banda 15 %-35 %** (se vuelve a 25 %) y **revisión anual**.
- Variantes probadas: solo bandas, solo anual, sin rebalanceo, y control sin costes.

**Idea**: ninguna previsión. Cada pata cubre un escenario económico distinto, y se acepta ganar menos a cambio de caídas pequeñas.

### 60/40 clásica
**Idea**: la bolsa aporta el crecimiento y los bonos amortiguan. El riesgo es el mismo a los 58 que a los 67.

`SPY` 60 % / `TLT` 40 %, **rebalanceo anual** con comisiones de IBKR. Es la referencia de cartera equilibrada.
(En el notebook hay además un 60/40 con pesos constantes rebalanceado a diario y sin costes: 8,15 % anual.)

### 100 % S&P 500
`SPY` comprado y mantenido (buy & hold), sin rebalanceo.

**Idea**: máxima rentabilidad esperada, sin ningún amortiguador.

### Glide path (60/40 → 40/60)

**Qué es.** Un *glide path* («senda de descenso», como la de un avión que aterriza) es un calendario fijado de antemano que **baja el peso de la bolsa según se acerca la jubilación**. Es lo que hacen los fondos de ciclo de vida o con fecha objetivo. Aquí se empieza con un 60 % en bolsa a los 58 años y se llega al 40 % a los 67:

| Edad | 58 | 59 | 60 | 61 | 62 | 63 | 64 | 65 | 66 | 67 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bolsa | 60 % | 58 % | 56 % | 54 % | 52 % | 50 % | 48 % | 46 % | 43 % | 40 % |

**Para qué sirve.** Una caída a los 59 deja ocho años para recuperarse; la misma caída a los 66 obliga a empezar a retirar dinero de una cartera hundida. Es el *riesgo de secuencia*: importa cuándo llega la caída, no solo cuánto cae. Ejemplo aritmético: si la bolsa cae un 40 % a los 66 años y los bonos no se mueven, un 60/40 pierde un 24 % y el glide path, con un 43 % en bolsa, un 17 %.

**Cómo se aplica.** Una vez al año, en el aniversario, se vende bolsa y se compran bonos hasta el peso que toca. No depende de previsiones ni de cómo vaya el mercado.

**Qué cuesta.** Menos bolsa significa menos rentabilidad esperada. Y solo protege si lo que se compra es más estable que la bolsa: por eso importa **a qué tipo de bonos** se va.

**Variantes probadas** (para el 60/40 fijo y para el glide path):

- **Bonos largos** (`TLT`, Tesoro de EE. UU. a más de 20 años): dan más renta, pero su precio cae mucho cuando suben los tipos.
- **Letras del Tesoro** (`BIL`, vencimiento muy corto): apenas oscilan y rinden poco.

---

## 2. Datos y método

### Fuentes y periodo
- **Precios y retornos**: dataset `us_data` de QLib (`~/.qlib/qlib_data/us_data`), 15.484 tickers; aquí solo se usan SPY, TLT, BIL y GLD.
- **Fecha de inicio 2007-05-30**: la marca `BIL` (existe desde 2007-05-30). `GLD` existe desde 2004-11-18, `TLT` y `SHY` desde 2002-07-30, `SPY` desde 1999-12-31.
- **Inflación**: `CPIAUCSL` (CPI-U, desestacionalizado) de **FRED**, cacheado en `work/estrategias/data/CPIAUCSL.csv` (se descarga si falta). *Aviso*: el ticker `CPI` del dataset `us_data` es un **ETF** (IQ Real Return), no el índice de inflación.
- **Tipo de cambio**: `DEXUSEU` (USD por EUR) de FRED, para convertir resultado a euros: 1,3453 (2007-05-30) → 1,0674 (2026-12-15).

### Campo de retorno: atención a `$change`
En `us_data`, `$change` se calcula con `YahooNormalize.calc_change` sobre el **cierre sin ajustar** → **no incluye dividendos**.
La rentabilidad total se obtiene del cierre ajustado: `pct_change($close)`.

| Pata | `$change` (solo precio) | `pct_change($close)` (total) | Diferencia |
|---|---:|---:|---:|
| SPY | 7,99 % | 10,04 % | +2,05 pp |
| TLT | −0,26 % | 2,89 % | +3,14 pp |
| BIL | 0,00 % | 1,42 % | +1,42 pp |
| GLD | 8,85 % | 8,85 % | 0,00 pp |

> **No mezclar convenciones**: los datasets construidos por `scripts/build_extra_universes.py` (Europa, ETFs, futuros) multiplican primero el cierre por el factor y calculan `change = close.pct_change()` → **ahí `$change` sí es retorno total**. Todo backtest debe comprobar este convenio en su propio dataset.
Todo backtest debe comprobar este convenio en su propio dataset.

**Revisión del 2026-12-26** en `work/` y `scripts/`: no he encontrado ningún backtest que use mal `$change` como retorno.

| Dónde | Dataset | ¿Correcto? |
|---|---|---|
| `work/auto_trading_system/evaluar_stoxx600.py` y `walkforward_stoxx600.py` | `eu600_data` | Sí: ahí `$change` coincide con `pct_change($close)`. La referencia, `EXSA_DE`, tiene los dividendos completos en el periodo de prueba (desde 2020) |
| `scripts/graph_stoxx600.ipynb` (gráfico, no backtest) | `eu600_data` | Sí: empieza en 2020, cuando los datos del ETF ya traen los dividendos |
| `permanent_portfolio.py` y su notebook | `us_data` | Lo leen solo para mostrar la diferencia; simulan con `pct_change($close)` |
| Backtests con el motor de Qlib | `us_data` y otros | Sí: `$change` solo fija el límite de variación diaria. La referencia se calcula con `$close` |

Es una búsqueda en el código más una comprobación numérica con cinco valores de `eu600_data` y cinco de `us_data`; no he vuelto a ejecutar esos backtests.

### Comisiones (Interactive Brokers, tarifas de su web)
| Modelo | Comisión | Mínimo por orden | Notas |
|---|---|---|---|
| **Fixed** (usado) | 0,005 USD/acción | 1,00 USD | Todo incluido (exchange, clearing, regulatorio) |
| Tiered | 0,0005-0,0035 USD/acción | 0,35 USD | + tasas regulatorias (SEC ~0,278 pb en ventas) |
| Lite | 0 USD | sin mínimo | Solo residentes en EE. UU. |

Ejemplo con una orden de 25.000 USD al inicio del periodo: Fixed 1,00-1,93 USD; Tiered 1,27-2,05 USD; Lite 0.

**Impacto medido**: 6,70 % anual sin costes frente a 6,67 % con Fixed (≈3 pb/año en 100.000 USD; ≈80 USD acumulados en 19,5 años).

### Simulación
- Valor de cada pata con acciones enteras implícitas (fraccionadas), actualizado cada día con el retorno total.
- Rebalanceo: se recalcula el peso; si procede, se compran/venden acciones y la comisión se descuenta del capital.
- Métricas: CAGR, volatilidad anualizada, Sharpe (sin tasa libre de riesgo: media/desviación × √252), caída máxima, peor y mejor año natural.
- No incluye horquilla ni impuestos.

### Cómo ejecutarlo

Las simulaciones se ejecutan en **Ubuntu (WSL)**, donde está el dataset (`~/.qlib/qlib_data/us_data`), con el entorno de conda **`qlib`**.

1. Abre Ubuntu, entra en el proyecto y activa el entorno:

   ```bash
   cd /mnt/d/src/qlib
   conda activate qlib
   ```

2. Comprueba que están los datos. Debe salir la última fecha disponible:

   ```bash
   tail -1 ~/.qlib/qlib_data/us_data/calendars/day.txt
   ```

3. Lanza la simulación que quieras:

   ```bash
   # Todas las estrategias con el mismo método: tablas de §0 y §3.6
   python work/estrategias/comparar_estrategias.py --cost fixed --capital 50000

   # La misma comparación en euros: tablas de §3.7 (usa eu_etf_data)
   python work/estrategias/comparar_estrategias_eur.py --muestra principal
   python work/estrategias/comparar_estrategias_eur.py --muestra crisis
   python work/estrategias/comparar_estrategias_eur.py --muestra europa
   python work/estrategias/comparar_estrategias_eur.py --muestra usd        # USD, mismas entradas
   python work/estrategias/comparar_estrategias_eur.py --muestra divisa     # §3.8: con y sin cobertura

   # SHY en lugar de BIL, y sensibilidad a la horquilla: §3.9
   python work/estrategias/comparar_estrategias.py --cash SHY
   python work/estrategias/comparar_estrategias.py --cash SHY --spread 5

   # Retirada en euros desde los 67: §4
   python work/estrategias/retirada_eur.py --muestra 2008
   python work/estrategias/retirada_eur.py --muestra 2009                   # con Cartera Permanente

   # Solo glide path frente a 60/40 fijo, con bonos largos o con letras del Tesoro
   python work/estrategias/glide_path.py --cost fixed --capital 50000 --bond TLT
   python work/estrategias/glide_path.py --cost fixed --capital 50000 --bond BIL

   # Cartera Permanente en el periodo completo (§3.1)
   python work/estrategias/permanent_portfolio.py --cost fixed
   ```

| Opción | Valores | Qué cambia |
|---|---|---|
| `--cost` | `fixed`, `tiered`, `lite` | Tarifa de Interactive Brokers |
| `--capital` | una cantidad en USD | Capital inicial (no existe en `permanent_portfolio.py`) |
| `--bond` | `TLT`, `BIL` | Pata de bonos (solo en `glide_path.py`) |
| `--muestra` | `principal`, `crisis`, `europa`, `usd`, `divisa`; o `2008`, `2009` | Muestra, en `comparar_estrategias_eur.py` y en `retirada_eur.py` |
| `--cash` | `BIL`, `SHY` | Pata corta (solo en `comparar_estrategias.py`) |
| `--spread` | puntos básicos | Media horquilla por orden (ídem) |
| `--paths`, `--years` | 10.000 y 25 | Trayectorias y años del remuestreo (solo en `retirada_eur.py`) |
| `--ipc` | `es`, `euro` | IPCA de España o de la zona euro (solo en `comparar_estrategias_eur.py`) |

- **Fechas**: el periodo está fijado en `START` y `END`, dentro de `permanent_portfolio.py`. Para usar datos más recientes hay que cambiar `END`; las cifras de este documento cambiarán.
- **Memoria**: Ubuntu tiene unos 8 GB. Mejor no lanzarlo a la vez que un entrenamiento.
- **Notebook**: `work/estrategias/permanent_portfolio.ipynb`. La sección 11 es la del glide path, ya ejecutada.
- **Pruebas** (usan datos sintéticos; necesitan `pip install pytest`): `python -m pytest work/estrategias/test_glide_path.py work/estrategias/test_comparar_estrategias.py work/estrategias/test_comparar_estrategias_eur.py work/estrategias/test_retirada_eur.py`

---

## 3. Resultados

### 3.1 Métricas (100.000 USD iniciales, 2007-05-30 → 2026-12-15)

Estas tablas (§3.1 a §3.5) miden **una sola inversión de 19,5 años**. Para comparar estrategias a 9 años, usar §3.6.

| Estrategia | CAGR % | Vol % | Sharpe | MaxDD % | Peor año % | Mejor año % |
|---|---:|---:|---:|---:|---:|---:|
| **PP bandas+anual** | 6,67 | 7,49 | 0,90 | **−16,97** | −12,14 | 22,35 |
| PP solo bandas | 6,92 | 7,78 | 0,90 | −18,23 | −13,21 | 23,18 |
| PP solo anual | 6,60 | 7,43 | 0,90 | −16,97 | −12,14 | 22,35 |
| PP sin rebalanceo | 6,92 | 9,09 | 0,78 | −20,35 | −15,04 | 28,73 |
| PP 25×4 sin costes (control) | 6,70 | 7,56 | 0,90 | −17,34 | −12,37 | 21,26 |
| **60/40 anual con costes** | 7,96 | 10,91 | 0,76 | −28,26 | −23,30 | 24,40 |
| 60/40 pesos constantes sin costes | 8,15 | 11,52 | 0,74 | −29,92 | −22,83 | 24,74 |
| **100 % SPY** | 10,04 | 19,72 | 0,58 | **−55,19** | −36,80 | 32,31 |

Rentabilidad **real** (descontando el 2,54 % anual del CPI): PP 4,03 % · 60/40 5,28 % · SPY 7,31 %.
Correlación diaria PP–SPY: 0,48.

### 3.2 Capital final desde 10.000 (mismas fechas, con comisiones)

| Estrategia | Si inviertes 10.000 USD | Si inviertes 10.000 EUR* |
|---|---:|---:|
| PP bandas+anual | 35.093 USD (×3,51) | 44.230 EUR |
| 60/40 anual | 44.530 USD (×4,45) | 56.123 EUR |
| 100 % SPY | 64.759 USD (×6,48) | 81.620 EUR |

\* Compra de USD con euros al inicio (1,3453) y vuelta a euros al final (1,0674): el dólar se depreció ~21 % frente al euro en el periodo, lo que añadió ~26 % al resultado en euros. **Es un efecto de este periodo, no un argumento para invertir en dólares.**

Nota: con 10.000 el mínimo de 1 USD por orden de IBKR pesa algo más — PP 35.093 frente a 35.242 (escala 100.000) y 60/40 44.530 frente a 44.613.

### 3.3 Por año (%, 10.000 USD iniciales; 2007 y 2026 parciales)

| Año | PP | 60/40 | SPY |
|---|---:|---:|---:|
| 2007 | 9,1 | 2,5 | −3,4 |
| 2008 | 1,8 | −8,8 | −36,8 |
| 2009 | 6,9 | 5,5 | 26,4 |
| 2010 | 13,4 | 12,8 | 15,1 |
| 2011 | 11,4 | 14,9 | 1,9 |
| 2012 | 6,0 | 10,2 | 16,0 |
| 2013 | −2,5 | 13,7 | 32,3 |
| 2014 | 9,4 | 18,8 | 13,5 |
| 2015 | −2,8 | 0,1 | 1,2 |
| 2016 | 5,3 | 7,7 | 12,0 |
| 2017 | 11,1 | 16,7 | 21,7 |
| 2018 | −1,6 | −3,3 | −4,6 |
| 2019 | 16,3 | 24,4 | 31,2 |
| 2020 | 15,4 | 18,2 | 18,3 |
| 2021 | 5,1 | 15,5 | 28,7 |
| 2022 | −12,1 | −23,3 | −18,2 |
| 2023 | 11,6 | 16,9 | 26,2 |
| 2024 | 12,1 | 11,7 | 24,9 |
| 2025 | 22,3 | 12,3 | 17,7 |
| 2026 | −2,5 | 0,8 | 2,9 |

### 3.4 Caídas dentro del año (%, máximo → mínimo del año)

| Año | PP | SPY | Comentario |
|---|---:|---:|---|
| 2008 | −14,4 | −50,8 | crisis financiera |
| 2011 | −3,7 | −23,5 | crisis del euro / deuda EE. UU. |
| 2018 | −5,4 | −19,3 | cuarto trimestre |
| 2020 | −10,8 | −33,7 | COVID |
| 2022 | **−17,0** | −24,5 | acciones y bonos a la vez (subida de tipos) |
| 2025 | −4,9 | −18,8 | |

### 3.5 Los años malos del PP: 2013 y 2015

**2013** — PP −2,5 % (caída intra-anual −7,2 %), SPY +32,3 %:

| Pata | Retorno 2013 | Contribución (25 %) |
|---|---:|---:|
| SPY | +32,3 % | +8,1 pp |
| TLT | −13,4 % | −3,3 pp |
| GLD | **−28,3 %** | −7,1 pp |
| BIL | −0,1 % | 0,0 pp |

*"Taper tantrum"*: el 22 de mayo de 2013 Bernanke insinúa reducir el QE3 → el bono a 10 años pasa de ~1,6 % a ~3,0 % en diciembre; peor año de los bonos largos en una década. El oro firma su peor año en décadas (tipos reales al alza, fin del QE, salidas de los ETF de oro). Las dos coberturas cayeron a la vez mientras la bolsa se disparaba. Los pesos derivaron hasta SPY 33,9 % y GLD 18,3 %: **no se cruzó la banda 15-35 %** → solo actuó la revisión anual de enero de 2014 (vender acciones, comprar oro).

**2015** — PP −2,8 % (caída intra-anual −7,0 %), SPY +1,2 %: GLD −10,7 % (−2,7 pp), TLT −1,8 % (−0,4 pp), SPY +1,2 % (+0,3 pp), BIL 0. Año plano en bolsa, con la Fed preparando la primera subida de tipos en nueve años (diciembre de 2015) y dólar fuerte. Pesos entre 22,7 % y 26,6 %: no saltó ninguna banda, solo el rebalanceo anual de enero de 2016.

**Lectura**: el PP no es "ganar todos los años". Normalmente una pata compensa a otra; cuando el régimen castiga a dos a la vez (2013: bonos y oro; 2022: acciones y bonos), el año sale negativo pero moderado. El coste real de esos años no es la pérdida sino la **oportunidad perdida** (en 2013 el PP se quedó 35 puntos por detrás del índice).

### 3.6 Comparación común: 50.000 USD durante 9 años (58 → 67)

**Método.** Se simula entrar cada mes desde mayo de 2007 y salir 9 años después: 128 ventanas, la última hasta el 2026-12-01. Todas las estrategias comparten fechas, capital, comisiones (IBKR Fixed), rentabilidad total con dividendos e **inflación observada** en cada ventana (CPI de FRED). El 60/40, el glide path y el PP se revisan en cada aniversario de la entrada; el PP, además, cuando una pata sale de la banda 15-35 %. No hay aportaciones, impuestos ni horquilla.

**Rentabilidad y capital final (mediana de las 128 ventanas)**

| Estrategia | Nominal anual | Real anual | Capital nominal (USD) | Capital real (USD) |
|---|---:|---:|---:|---:|
| 100 % SPY | 13,44 % | 10,81 % | 155.607 | 125.901 |
| 60/40 fijo (`TLT`) | 9,08 % | 6,53 % | 109.284 | 88.349 |
| Glide path (`TLT`) | 7,98 % | 6,02 % | 99.767 | 84.621 |
| 60/40 fijo (`BIL`) | 8,44 % | 6,09 % | 103.662 | 85.089 |
| Glide path (`BIL`) | 7,48 % | 5,11 % | 95.726 | 78.296 |
| PP | 5,83 % | 3,79 % | 83.249 | 69.861 |

El capital real está en dólares del mes de entrada: es lo que se podría comprar. Cada mediana se calcula por separado, así que la nominal y la real pueden venir de ventanas distintas.

**Qué pasó en las ventanas malas**

| Estrategia | Capital nominal, peor | Capital real, peor | Capital real, percentil 10 | Caída máxima, mediana | Caída máxima, peor | Caída en los 3 últimos años, mediana | Ídem, peor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 % SPY | 82.351 | 71.042 | 94.559 | −33,7 % | −55,2 % | −19,4 % | −33,7 % |
| 60/40 fijo (`TLT`) | 87.650 | 67.408 | 74.689 | −24,1 % | −28,7 % | −15,8 % | −27,7 % |
| Glide path (`TLT`) | 77.917 | 59.923 | 65.266 | −24,3 % | −29,8 % | −15,6 % | −29,8 % |
| 60/40 fijo (`BIL`) | 71.333 | 61.537 | 72.031 | −21,2 % | −34,7 % | −11,8 % | −21,8 % |
| Glide path (`BIL`) | 65.626 | 56.922 | 67.424 | −17,5 % | −34,0 % | −9,0 % | −17,8 % |
| PP | 72.618 | 56.124 | 59.821 | −13,4 % | −17,9 % | −10,4 % | −17,9 % |

**Glide path menos 60/40 fijo, en la misma ventana y con los mismos bonos**

| | Con `TLT` | Con `BIL` |
|---|---:|---:|
| Capital final nominal, diferencia mediana | −9.065 USD | −8.120 USD |
| Ventanas en que el glide path acaba con más capital | 2 % | 0 % |
| Caída máxima de toda la ventana, diferencia mediana | 0,0 pp | 2,0 pp menos |
| Ventanas en que cae menos | 48 % | 89 % |
| Caída en los 3 últimos años, diferencia mediana | 0,1 pp menos | 3,3 pp menos |
| Ventanas en que cae menos en ese tramo | 54 % | 100 % |

#### Por qué el glide path con bonos largos no protegió

En 2022 los bonos largos cayeron **más** que la bolsa. Entre el 3 de enero y el 14 de octubre, `SPY` perdió un 24,3 %, `TLT` un 30,6 % y `BIL` ganó un 0,6 %. El glide path había cambiado bolsa por `TLT`, así que llegó a ese año con más peso en lo que más cayó.

- En 56 de las 128 ventanas, el punto más bajo del glide path con `TLT` está en 2022.
- Antes de 2022, la bolsa y `TLT` solían moverse en sentido contrario (correlación diaria −0,43). Desde 2022, no (+0,10).
- Las ventanas que terminaron antes de 2022 dejaron 122.915 USD de mediana con el glide path (`TLT`). Las que terminaron después de la caída, 89.554 USD.

Cuando la gran caída llega al principio, como en 2008, el glide path tampoco ayuda con ningún bono: las dos carteras tienen aún casi el mismo 60 % en bolsa.

#### Cómo leer estas cifras

- **No son una previsión.** En 19,5 años solo caben **2 ventanas de 9 años sin solaparse**, y dos consecutivas comparten el 99 % de los días. Los porcentajes de ventanas describen este periodo; no son probabilidades.
- **La muestra favorece a la bolsa.** Para planificar, un 4-5 % real para la bolsa es una referencia más prudente que el 10,81 % de la tabla.
- **Son dólares**, no euros. La misma comparación en euros está en §3.7.

### 3.7 La misma comparación en euros, con ETFs UCITS

**Método.** El de §3.6: 50.000 EUR, ventanas de 9 años, una por mes de entrada, mismas reglas de rebalanceo y rentabilidad total. Cambian tres cosas:

- **ETFs** de Xetra, en euros y de acumulación (dataset `eu_etf_data`).
- **Comisiones**: IBKR Fixed con SmartRouting para Alemania, 0,05 % por orden con un mínimo de 3 EUR.
- **Inflación**: IPCA de España. Con el de la zona euro, la rentabilidad real mediana sale entre 0,1 y 0,4 puntos más baja.

| Papel | ETF | ISIN |
|---|---|---|
| Bolsa mundial | `EUNL_DE` (iShares Core MSCI World) | IE00B4L5Y983 |
| Bolsa mundial, desde 2008 | `DBXW_DE` (Xtrackers MSCI World Swap) | LU0274208692 |
| Bolsa europea | `XSX6_DE` (Xtrackers STOXX Europe 600) | LU0328475792 |
| Deuda pública euro, todos los plazos | `XGLE_DE` (Xtrackers II Eurozone Government Bond) | LU0290355717 |
| Renta fija corta: deuda pública euro 1-3 años | `DBXP_DE` (Xtrackers II Eurozone Government Bond 1-3) | LU0290356871 |
| Bonos largos del PP: más de 25 años | `DBXG_DE` (Xtrackers II Eurozone Government Bond 25+) | LU0290357846 |
| Liquidez del PP | `XEON_DE` (Xtrackers II EUR Overnight Rate Swap) | LU0290358497 |
| Oro del PP | `4GLD_DE` (Xetra-Gold, es un ETC) | DE000A0S9GB0 |

**Tres muestras**

| Muestra | Bolsa | Entradas | Ventanas | Caben sin solaparse |
|---|---|---|---:|---:|
| **Principal** (con PP) | `EUNL_DE` | 2009-11-13 a 2017-12-01 | 98 | 1 |
| Con la crisis de 2008 (sin PP: falta el oro) | `DBXW_DE` | 2008-01-02 a 2017-12-01 | 120 | 2 |
| Bolsa europea (sin PP) | `XSX6_DE` | 2009-01-20 a 2017-12-01 | 108 | 1 |

Las tres terminan, como tarde, el 2026-12-01.

**Muestra principal: rentabilidad y capital final (mediana de las 98 ventanas)**

| Estrategia | Nominal anual | Real anual | Capital nominal (EUR) | Capital real (EUR) |
|---|---:|---:|---:|---:|
| 100 % bolsa mundial | 11,54 % | 9,42 % | 133.561 | 112.465 |
| 60/40 fijo (deuda euro, todos los plazos) | 7,57 % | 5,32 % | 96.425 | 79.738 |
| Glide path (deuda euro, todos los plazos) | 6,43 % | 4,31 % | 87.603 | 73.082 |
| 60/40 fijo (renta fija corta) | 7,22 % | 4,97 % | 93.615 | 77.379 |
| Glide path (renta fija corta) | 6,29 % | 4,01 % | 86.548 | 71.203 |
| PP | 6,10 % | 3,92 % | 85.230 | 70.653 |

**Muestra principal: qué pasó en las ventanas malas**

| Estrategia | Capital nominal, peor | Capital real, peor | Capital real, percentil 10 | Caída máxima, mediana | Caída máxima, peor | Caída en los 3 últimos años, mediana | Ídem, peor |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 % bolsa mundial | 104.015 | 92.652 | 98.483 | −33,6 % | −33,6 % | −21,7 % | −33,6 % |
| 60/40 fijo (todos los plazos) | 82.291 | 67.142 | 69.950 | −22,0 % | −22,6 % | −16,0 % | −22,5 % |
| Glide path (todos los plazos) | 74.599 | 60.857 | 63.957 | −18,6 % | −21,3 % | −16,5 % | −18,9 % |
| 60/40 fijo (renta fija corta) | 82.332 | 67.130 | 70.112 | −21,9 % | −22,5 % | −13,2 % | −22,5 % |
| Glide path (renta fija corta) | 75.575 | 61.869 | 65.232 | −18,3 % | −21,3 % | −10,0 % | −18,8 % |
| PP | 69.749 | 56.458 | 61.746 | −13,4 % | −14,7 % | −12,8 % | −14,7 % |

**Glide path menos 60/40 fijo, en la misma ventana y con los mismos bonos**

| | Principal, todos los plazos | Principal, renta fija corta | Desde 2008, todos los plazos | Desde 2008, renta fija corta | Europa, renta fija corta |
|---|---:|---:|---:|---:|---:|
| Capital final nominal, diferencia mediana | −7.642 EUR | −6.953 EUR | −7.238 EUR | −6.900 EUR | −4.039 EUR |
| Ventanas en que acaba con más capital | 0 % | 0 % | 0 % | 0 % | 0 % |
| Caída máxima, diferencia mediana | 2,5 pp menos | 2,5 pp menos | 2,5 pp menos | 2,5 pp menos | 2,6 pp menos |
| Ventanas en que cae menos | 100 % | 100 % | 93 % | 93 % | 100 % |
| Caída en los 3 últimos años, diferencia mediana | 2,9 pp menos | 3,1 pp menos | 2,9 pp menos | 3,1 pp menos | 2,7 pp menos |
| Ventanas en que cae menos en ese tramo | 74 % | 100 % | 79 % | 100 % | 100 % |

**Otras muestras (medianas)**

| Estrategia | Desde 2008: capital real (EUR) | Desde 2008: caída máxima, peor | Europa: real anual | Europa: capital real (EUR) | Europa: caída máxima, peor |
|---|---:|---:|---:|---:|---:|
| 100 % bolsa | 111.939 | −47,5 % | 5,84 % | 83.309 | −36,1 % |
| 60/40 fijo (todos los plazos) | 87.384 | −27,0 % | 3,38 % | 67.409 | −24,8 % |
| Glide path (todos los plazos) | 82.895 | −26,7 % | 2,82 % | 64.205 | −23,5 % |
| 60/40 fijo (renta fija corta) | 80.020 | −27,3 % | 2,80 % | 64.103 | −24,1 % |
| Glide path (renta fija corta) | 74.150 | −27,0 % | 2,24 % | 61.052 | −22,8 % |

#### Qué confirma y qué matiza

- **Se mantiene la recomendación** (§4): el glide path no da más dinero. En la muestra principal costó unos 7.000 EUR de mediana y no acabó por delante en ninguna ventana.
- **La renta fija corta vuelve a ser la que mejor cumple**: redujo la caída de los tres últimos años en todas las ventanas, unos 3 puntos, casi lo mismo que en dólares.
- **Matiz: en euros, el glide path también protegió con deuda de todos los plazos**, aunque menos: en ese tramo falló en una de cada cuatro ventanas. No contradice a §3.6. `TLT` tiene bonos a más de 20 años, y `XGLE_DE`, de todos los plazos, así que cae menos cuando suben los tipos.
- **PP**: otra vez la caída más pequeña, y por debajo del 60/40 (todos los plazos) en el 98 % de las ventanas en capital real. Quedó casi igualado con el glide path de renta fija corta.
- **La bolsa europea rindió mucho menos que la mundial**: 5,8 % real frente a 9,4 %, con fechas de entrada algo distintas. El resultado depende de qué bolsa se elija, no solo del reparto.

#### El efecto de 2022 en los bonos en euros

Entre el 3 de enero y el 14 de octubre de 2022: bolsa mundial −12,9 %; deuda euro de todos los plazos **−18,0 %**; deuda a 1-3 años **−4,2 %**; deuda a más de 25 años **−40,8 %**; monetario −0,3 %; oro +6,0 %. En euros, la bolsa cayó menos que los bonos largos y que la deuda general.

Capital nominal mediano (EUR) según cuándo termina la ventana, en la muestra principal:

| Estrategia | Antes de 2022 (39 ventanas) | Durante 2022 (11) | Después de 2022 (48) |
|---|---:|---:|---:|
| 100 % bolsa mundial | 137.769 | 138.143 | 132.195 |
| 60/40 fijo (todos los plazos) | 107.662 | 98.787 | 90.415 |
| Glide path (todos los plazos) | 101.981 | 90.616 | 82.650 |
| 60/40 fijo (renta fija corta) | 96.476 | 93.482 | 91.542 |
| Glide path (renta fija corta) | 89.664 | 86.064 | 84.491 |
| PP | 87.096 | 82.770 | 81.164 |

La ventaja de la deuda de todos los plazos sobre la corta viene de las ventanas que acabaron antes de 2022, con los tipos bajando. En las que acabaron después, la corta quedó algo por delante.

#### ¿Divisa o periodo? El resultado en dólares con las mismas entradas

Mismas 98 fechas de entrada, con los ETFs y las comisiones de §3.6:

| Estrategia | Nominal anual | Real anual | Capital nominal (USD) | Capital real (USD) | Caída máxima, mediana |
|---|---:|---:|---:|---:|---:|
| 100 % SPY | 13,65 % | 10,94 % | 158.154 | 127.301 | −33,7 % |
| 60/40 fijo (`TLT`) | 9,06 % | 5,70 % | 109.118 | 82.362 | −27,4 % |
| Glide path (`TLT`) | 7,57 % | 4,32 % | 96.421 | 73.145 | −28,5 % |
| 60/40 fijo (`BIL`) | 8,72 % | 6,12 % | 106.106 | 85.312 | −21,2 % |
| Glide path (`BIL`) | 7,70 % | 5,22 % | 97.519 | 79.021 | −17,2 % |
| PP | 5,74 % | 3,44 % | 82.616 | 67.819 | −16,9 % |

Con las mismas fechas, la bolsa en dólares sigue rindiendo unos 2 puntos más al año que la mundial en euros: esa diferencia no se debe al periodo. Tampoco es solo la divisa, porque se comparan mercados distintos: bolsa de EE. UU. con bolsa mundial, y deuda americana con europea. El periodo sí pesa en los bonos largos: el capital real mediano del glide path con `TLT` baja de 84.621 USD (§3.6) a 73.145 USD.

#### Calidad de los datos: qué se ha comprobado

- **A los ETFs de reparto les faltan dividendos en Yahoo.** `EXSA_DE`, `EUNH_DE`, `IBCA.DE` e `IBCL.DE` no traen ninguno anterior a 2013-2014. Desde 2009, el cierre ajustado de `EXSA_DE` da un 9,62 % anual frente al 10,40 % oficial, y el de `EUNH_DE`, un 1,28 % frente al 1,88 %. Por eso aquí todos los ETFs son de acumulación.
- **Contraste con la rentabilidad total que publica iShares** para fondos del mismo índice o parecido:

| ETF usado | Anual | Referencia oficial | Anual | Desde |
|---|---:|---|---:|---|
| `EUNL_DE` | ×7,63 en total | El propio fondo, pasado a euros con el cambio del BCE | ×7,68 en total | 2009-11 |
| `XSX6_DE` | 10,42 % | `EXSA` (mismo índice) | 10,40 % | 2009-01 |
| `XGLE_DE` | 1,85 % | `EUNH` (índice parecido) | 1,88 % | 2009-04 |
| `DBXP_DE` | 1,27 % | iShares 1-3 años (índice distinto) | 1,50 % | 2008-01 |
| `DBXG_DE` | 2,20 % | iShares 15-30 años (plazo más corto) | 2,70 % | 2008-01 |

- **`DBXG_DE` no tiene una referencia oficial de su mismo plazo.** Se mueve a la par que la de 15-30 años (correlación semanal 0,95-0,98 desde 2010) y con más intensidad, como corresponde. Con la serie oficial de 15-30 años en su lugar, el PP daría un 5,95 % nominal y un 3,82 % real, con una caída máxima mediana del −12,3 %: la lectura no cambia.
- **`DBXW_DE` venía en dólares en 2008** y en dos tramos sueltos de 2014 y 2025. Se pasa a euros con el cambio del BCE. Corregido, pierde un 38,2 % en 2008 y su caída máxima es del 47,5 %; el fondo de iShares del mismo índice, un 37,0 % y un 47,0 %.
- **2008 no tiene volumen** en Yahoo para estos ETFs: los precios de ese año pueden ser valores indicativos y no cruces reales.
- **`XEON_DE`** sigue al EONIA del BCE menos la comisión: 0,59 % frente a 0,72 % en 2009.

#### Limitaciones propias de esta sección

- **Menos historia que en dólares.** En la muestra principal cabe **una sola** ventana sin solaparse: es, en la práctica, una única historia contada desde 98 fechas. Los porcentajes de ventanas no son probabilidades.
- **La muestra principal no incluye 2008.** La que sí lo incluye no tiene PP, y la crisis cae siempre al principio de la ventana, cuando el glide path aún no se ha separado del 60/40.
- **La bolsa mundial va sin cubrir la divisa**: parte de su rentabilidad es el movimiento del dólar (§3.8).
- `DBXW_DE`, `XEON_DE` y otros fondos parecidos son sintéticos (usan *swaps*). Aquí sirven para medir; no es una propuesta de compra.
- Siguen sin contarse la horquilla, los impuestos y las aportaciones.

### 3.8 Bolsa mundial con y sin cobertura de divisa

**Qué se compara.** `EUNL_DE` (sin cubrir) con `IBCH_DE` (iShares MSCI World EUR Hedged, IE00B441G979): mismo índice, pero con las divisas cubiertas a euros cada mes. Es de acumulación, no reparte dividendos y cuesta un 0,55 % anual, frente al 0,20 % de `EUNL_DE`. Son 82 ventanas de 9 años, con entradas del 2011-03-24 (primer dato de `IBCH_DE`) al 2017-12-01; sin solaparse solo cabe una. La renta fija es la corta (`DBXP_DE`).

| Mediana de las 82 ventanas | Nominal anual | Real anual | Capital nominal (EUR) | Capital real (EUR) | Caída máxima | Caída en los 3 últimos años |
|---|---:|---:|---:|---:|---:|---:|
| 100 % bolsa, sin cubrir | 11,65 % | 9,28 % | 134.780 | 111.174 | −33,6 % | −21,7 % |
| 100 % bolsa, cubierta | 9,74 % | 7,05 % | 115.407 | 92.324 | −33,6 % | −23,7 % |
| 60/40, sin cubrir | 7,15 % | 4,72 % | 93.084 | 75.735 | −22,1 % | −13,4 % |
| 60/40, cubierta | 6,08 % | 3,47 % | 85.017 | 67.952 | −21,7 % | −16,4 % |
| Glide path, sin cubrir | 6,23 % | 3,75 % | 86.107 | 69.624 | −18,8 % | −10,2 % |
| Glide path, cubierta | 5,31 % | 2,64 % | 79.623 | 63.187 | −18,4 % | −13,9 % |

- **En este periodo, cubrir dio menos en todas las ventanas**: 8.693 EUR reales menos de mediana en el 60/40 y 7.047 en el glide path.
- **No redujo el riesgo de forma apreciable.** La volatilidad anual fue casi igual (15,2 % cubierta y 15,4 % sin cubrir) y la caída máxima también.
- **El dólar explica buena parte.** El euro pasó de 1,41 USD (2011-03-24) a 1,09 USD (2026-12-01), es decir, el dólar se encareció un 30 %. Sin cubrir, esa subida se gana; cubierto, no.
- **Cubrir también cuesta.** En las 15 ventanas en que el dólar bajó, la opción cubierta también quedó por detrás, entre un 6,5 % y un 14 % de capital. Influyen los 0,35 puntos más de gastos y, previsiblemente, que los tipos fueran más altos en EE. UU. que en la zona euro; no he medido cada parte por separado.
- **No demuestra que sin cubrir sea mejor en adelante.** Si el dólar cae con fuerza, ganará la cubierta: en 2017 y en 2025 lo hizo por unos 9 puntos. Es una sola historia, con el dólar al alza.

**Lectura para el plan.** No hay motivo para cambiar la bolsa sin cubrir por la cubierta, y la renta fija, que es la parte estable, ya está en euros. Quien quiera menos riesgo de divisa puede cubrir una parte.

**Validación de `IBCH_DE`.** Ficha de iShares: índice MSCI World 100% Hedged to EUR, acumulación, cotiza en Xetra. De 2016 a 2025, el precio de Yahoo se multiplicó por 2,633 y la rentabilidad oficial del fondo, por 2,650 (10,17 % y 10,23 % anual); en años sueltos difieren hasta 0,8 puntos. Desde agosto de 2013 rinde un 9,80 % anual frente al 9,98 % del ETF equivalente de Xtrackers (LU0659579733), que es más barato. **Sin contraste oficial antes de 2016**; además, cerca de la mitad de las sesiones de 2011 y 2012 no tienen volumen. La ficha avisa de que el fondo deja de cotizar en una bolsa el 2026-12-15, sin decir ahí en cuál: en Xetra hay precios hasta el 2026-12-23. Existe otro ETF cubierto más barato (IE000ONQ3X90, 0,14 %), pero solo desde octubre de 2023.

### 3.9 Ajustes: `SHY` en lugar de `BIL`, y la horquilla

Mismas 128 ventanas de §3.6, en USD. `SHY` es deuda del Tesoro a 1-3 años; `BIL`, letras a muy corto plazo.

| Mediana | Nominal anual, `BIL` → `SHY` | Real anual | Capital real (USD) | Caída máxima | Caída en los 3 últimos años |
|---|---:|---:|---:|---:|---:|
| 60/40 fijo | 8,44 → 8,51 % | 6,09 → 6,07 % | 85.089 → 84.962 | −21,2 → −20,5 % | −11,8 → −11,6 % |
| Glide path | 7,48 → 7,58 % | 5,11 → 5,02 % | 78.296 → 77.713 | −17,5 → −16,6 % | −9,0 → −9,0 % |
| PP | 5,83 → 5,93 % | 3,79 → 3,89 % | 69.861 → 70.472 | −13,4 → −13,4 % | −10,4 → −10,8 % |

- **Da prácticamente igual.** Con `SHY`, el glide path sigue por debajo del 60/40 en todas las ventanas (−8.259 USD de mediana) y sigue recortando la caída final en todas (2,8 puntos).
- **Horquilla: sensibilidad con un supuesto, no con datos.** Con una media horquilla de 5 puntos básicos por orden de rebalanceo (0,05 %), el capital final mediano baja entre 20 y 45 USD. Comprar al inicio y vender todo al final, que no está incluido, costaría unos 25 USD y otro 0,05 % de lo vendido. A este plazo no cambia ninguna conclusión.

---

## 4. Análisis para la jubilación (58 años, ~50.000 €, 9 años hasta los 67)

> **No soy asesor financiero registrado. Esto es análisis cuantitativo, no una recomendación regulada.**

### Lo que manda a esta edad
No es "qué estrategia da más", es **cuánta caída se aguanta sin tocar el dinero** hasta la jubilación y **qué retirada** se necesita después.

### Por qué esta estrategia y no otra

La referencia de este plan es un **60/40 en euros con glide path**. Los datos respaldan una parte de esa elección y otra no.

| Estrategia | A favor | En contra | Lectura |
|---|---|---|---|
| **100 % SPY** | La que más dio: 125.901 USD reales de mediana, y superó al 60/40 (`TLT`) en el 88 % de las ventanas | Caídas de hasta el −55 %, y del −34 % en los tres últimos años | Descartada por riesgo, no por resultado |
| **PP** | La caída máxima más baja: −13 % de mediana, −18 % la peor | La que menos dio: 69.861 USD reales. Quedó por debajo del 60/40 (`TLT`) en el 99 % de las ventanas | Solo si evitar caídas pesa más que todo lo demás |
| **60/40 fijo** | El punto intermedio: 85.000-88.000 USD reales de mediana | Caídas del −21 % al −24 % de mediana. Llega a los 67 con un 60 % en bolsa | **Respaldada por los datos** como cartera base |
| **Glide path con bonos largos** | Ninguna ventaja medida en este periodo | Menos capital que el 60/40 y las mismas caídas | **No respaldada** |
| **Glide path con renta fija corta** | Menos caída justo antes de jubilarse, en todas las ventanas (3,3 puntos de mediana) | Cuesta unos 8.100 USD de capital final (mediana) | Un seguro: razonable solo si se acepta el precio |

**En euros (§3.7) la lectura es la misma**, con cifras más bajas: 60/40 fijo, 77.000-80.000 EUR reales de mediana; glide path con renta fija corta, 71.203 EUR; PP, 70.653 EUR. El glide path con renta fija corta costó unos 7.000 EUR nominales y recortó unos 3 puntos la caída de los tres últimos años, en todas las ventanas. La fila de «bonos largos» se refiere a `TLT`: la deuda euro de todos los plazos es menos sensible a los tipos y sí protegió algo.

**100 % bolsa.** En estas ventanas incluso la peor entrada acabó con más capital real que la peor del 60/40 (`TLT`): 71.042 frente a 67.408 USD. El argumento en contra no es ese resultado, sino que exige aguantar una caída del 55 % sin vender y que otra muestra puede no recuperarse a tiempo.

**60/40 como base.** Reduce mucho las caídas de la bolsa sin renunciar a tanto crecimiento como el PP.

**Glide path como decisión aparte.** Si el objetivo fuera solo acabar con más dinero, los datos favorecen al 60/40 fijo. El motivo para usar el glide path es otro: no llegar a los 67 expuesto a una caída fuerte de la bolsa. Que el dinero vaya a renta fija corta no se elige porque rindiera más, ya que su mediana es inferior a la de `TLT`. Se elige porque es la que cumple esa función: los bonos largos añaden su propio riesgo cuando suben los tipos.

En cualquier caso, el capital es **un complemento, no una pensión**: retirar un 4 % anual de 78.000-88.000 USD reales son unos 3.100-3.500 USD al año; con las medianas en euros, 71.000-80.000 EUR reales, unos 2.800-3.200 EUR. Con un 3 %, más prudente para 25 años (ver «La fase de retirada, en euros»), unos 2.100-2.400 EUR. La pensión pública y las aportaciones de los 9 años que quedan pesan más que la elección de cartera: 2-3 k€/año aportados al 5 % añaden 25-30 k€.

### Qué haría yo
1. **Cartera de referencia: 60/40 en euros** (renta variable global en EUR + renta fija europea), no en dólares: la simulación en USD de este documento es una referencia, no una cartera invertible para un residente en euros (riesgo de divisa aleatorio: en este periodo el dólar se depreció un 21 %). La versión en euros (§3.7) respalda la misma elección. La bolsa mundial, **sin cubrir la divisa**: los datos no dan un motivo para pagar la cobertura (§3.8).
2. **Glide path, solo si se acepta su coste**: bajar el peso de la bolsa de forma preestablecida, ~2 puntos al año, hasta ~40/60 a los 67. Lo que sale de la bolsa debe ir a **renta fija corta o liquidez, no a bonos largos** (§3.6). Con ello se puede **construir un colchón** de 3-5 años de retiradas en renta fija corta o liquidez en los últimos años (para no vender bolsa en un año malo).
3. **Seguir aportando** y no tocar el capital; revisar una vez al año, sin decisiones improvisadas.
4. **A partir de los 67, planificar con una retirada del 3 %**, no del 4 %, y revisarla cada año. El 4 % solo con margen para recortar gasto en años malos.
5. **Vehículo: fondos indexados traspasables**, si sus gastos son parecidos a los de los ETFs. La ventaja fiscal es pequeña (ver «Fondos o ETFs» más abajo) y un fondo caro la anula. Falta confirmar si IBKR hace traspasos sin tributar. Consultar a un asesor fiscal.

### Glide path propuesto (ejemplo)

| Edad | Bolsa | Renta fija corta / liquidez |
|---|---:|---:|
| 58 (hoy) | 60 % | 40 % |
| 62 | 52 % | 48 % |
| 65 | 46 % | 54 % |
| 67 | 40 % | 60 % |
| 67+ | 40-45 % | 55-60 % (3-5 años de retiradas en renta fija corta) |

Variante a considerar (**"bond tent"**): subir el peso de bonos hasta ~70 % justo antes y durante los primeros años de jubilación (el momento de mayor riesgo de secuencia) y después volver a subir la bolsa. No está simulada.

### Comprobación con los datos: glide path frente a 60/40 fijo

> Esta sección usa solo bonos largos (`TLT`). En §3.6 están las demás estrategias, la variante con letras del Tesoro (`BIL`) y el papel de la caída de `TLT` en 2022.

`work/estrategias/glide_path.py` (191 líneas, pruebas en `test_glide_path.py`) simula entrar a los 58 y
llegar a los 67 con las dos carteras: misma pata (SPY/TLT), mismo calendario de rebalanceo (cada
aniversario) y mismas comisiones (IBKR fixed); solo cambia el peso objetivo. 128 ventanas de 9 años
(una por mes de entrada entre 2007-05-30 y 2026-12-16), con el capital inicial de 50.000 USD.

| Métrica (ventanas de 9 años) | Glide path 60→40 | 60/40 fijo |
|---|---:|---:|
| Capital final: peor / P10 / **mediana** / P90 / mejor | 77.918 / 87.319 / **99.767** / 128.091 / 147.169 | 87.650 / 96.093 / **109.284** / 136.051 / 156.805 |
| Capital final real (P10 / mediana / P90) | 65.266 / **84.621** / 110.346 | 74.689 / **88.348** / 115.217 |
| CAGR: peor / P10 / **mediana** / P90 / mejor | 5,05 / 6,39 / **7,98** / 11,02 / 12,74 % | 6,44 / 7,53 / **9,08** / 11,76 / 13,54 % |
| Caída máxima: peor / P10 / **mediana** / P90 / mejor | −29,8 / −29,4 / **−24,3** / −7,7 / −7,4 % | −28,7 / −27,7 / **−24,1** / −10,7 / −7,9 % |

Diferencia ventana a ventana (glide path − 60/40 fijo):

- **Capital final: mediana −9.065 USD** (rango −14.497 a +3.605); **el glide path gana solo en el 1,6 % de las ventanas**.
- **Caída máxima: mediana 0,00 pp** (rango −2,19 a +3,42; positivo = cae menos); **cae menos en el 48 % de las ventanas**.

**Conclusión**: en este periodo, el glide path **no redujo la caída máxima de forma apreciable** y
**restó ~9.000 USD de mediana** (≈ 1,1 pp de CAGR). Tiene sentido: la exposición a bolsa baja
al final del plan (años 62-67), pero las crisis del periodo (2008, 2020, 2022) cayeron en tramos
intermedios de muchas ventanas o al principio, cuando las dos carteras ya cotizan igual. La lección
para el caso real: el glide path protege del riesgo de secuencia **solo si la crisis llega cerca de la
jubilación**; si llega antes, la mejor caída se consigue con el colchón de renta fija corta (los 3-5
años de retiradas), que es lo que sí ataca ese riesgo.

Limitación importante: las 128 ventanas se solapan (dos consecutivas comparten el 99 % del tiempo);
sin solaparse solo caben 2, así que los percentiles describen este periodo, **no son probabilidades**.

Ventana a ventana y distribución completa: **sección 11 del notebook**
(`work/estrategias/permanent_portfolio.ipynb`, 2 gráficos) y
`.venv/bin/python work/estrategias/glide_path.py --cost fixed --capital 50000`.


### Comprobación con los datos: la fase de retirada (de los 67 en adelante)

Sección 12 del notebook. Se parte de **100.000 USD a los 67** (≈ los 50.000 € del plan tras 9 años al 60/40) y se
**retira cada mes 1/12 de la retirada anual, ajustada por el CPI**; la retirada sale proporcionalmente de las
patas, con rebalanceo anual al peso objetivo y comisiones IBKR Fixed. Cuatro carteras: 100 % SPY, 60/40 (SPY/TLT),
40/60 (SPY/TLT, llegada del glide path) y Cartera Permanente 25×4.

| Con retirada del 4 % anual | Capital final | Capital final real (USD de 2007) | Capital mínimo | ¿Se agota? |
|---|---:|---:|---:|---|
| 100 % SPY | 271.294 | **166.346** | 45.563 | no |
| 60/40 (TLT) | 208.184 | 127.650 | 72.370 | no |
| 40/60 (TLT) | 162.101 | 99.394 | 86.813 | no |
| Cartera Permanente | 153.378 | 94.045 | **92.641** | no |

- **Ninguna se agota** en 19,7 años y todas acaban por encima de los 100.000 USD nominales. En dólares de
  2007 (el CPI subió un 63 %) la bolsa gana con holgura (166 k) y las dos conservadoras acaban **empatando
  con la inflación** (99 k y 94 k).
- **El susto intermedio** es donde se ve el riesgo de secuencia: el capital mínimo es **45.563 USD** en 100 %
  SPY (cayó ~55 % en 2008 con retiradas en marcha), 72.370 en 60/40, 86.813 en 40/60 y **92.641 en el PP**.
- **Tasa máxima** que aguanta estos 19,7 años (bisección): **6,9 %** SPY · 7,7 % 60/40 · 7,8 % 40/60 · 7,4 % PP.
  Cifras altas porque el periodo fue excepcional: **no son un número para planificar** (la referencia clásica es
  el 4 % con ventanas de 30 años y periodos peores).
- Capital final con otras tasas (USD): al 3 % → 365 k / 265 k / 205 k / 199 k; al 5 % → 177 k / 152 k / 119 k /
  108 k; al 6 % → 83 k / 95 k / 76 k / 62 k.

**Limitación**: 19,7 años de datos = **una sola ventana** de retirada, la que empieza el 2007-05-30 (justo antes
_de_ la crisis financiera). Es un test exigente pero es una única historia: todo en USD, sin horquilla, impuestos
ni otras rentas.

### La fase de retirada, en euros

**Método.** El anterior, con los ETFs de §3.7: 100.000 EUR a los 67, retirada cada mes de 1/12 de la anual, ajustada por el IPCA de España y tomada de todas las patas en proporción, rebalanceo anual y comisiones de IBKR en Xetra, también al vender para retirar. «Se agota» el primer mes en que no se puede pagar la retirada completa. Código: `retirada_eur.py`.

#### Lo que habría pasado

**Desde el 2008-01-02** hasta el 2026-12-16 (19 años, con la crisis; bolsa `DBXW_DE`). Los precios subieron un 47 %.

| Cartera | Retirada | Capital final nominal (EUR) | Capital final real | Capital mínimo real | ¿Se agota? |
|---|---:|---:|---:|---:|---|
| 100 % bolsa mundial | 3 % | 317.630 | 215.894 | 54.262 | no |
| | 4 % | 243.602 | 165.577 | 53.329 | no |
| | 5 % | 169.575 | 115.261 | 52.397 | no |
| | 6 % | 95.548 | 64.944 | 51.464 | no |
| 60/40 (renta fija corta) | 3 % | 184.886 | 125.668 | 72.860 | no |
| | 4 % | 138.363 | 94.046 | 71.765 | no |
| | 5 % | 91.836 | 62.421 | 61.847 | no |
| | 6 % | 45.307 | 30.795 | 30.795 | no |
| 40/60 (renta fija corta) | 3 % | 131.321 | 89.259 | 82.705 | no |
| | 4 % | 94.290 | 64.089 | 64.089 | no |
| | 5 % | 57.255 | 38.916 | 38.916 | no |
| | 6 % | 20.221 | 13.744 | 13.744 | no |
| 40/60 (todos los plazos) | 3 % | 155.494 | 105.690 | 82.875 | no |
| | 4 % | 118.000 | 80.205 | 78.563 | no |
| | 5 % | 80.505 | 54.719 | 54.719 | no |
| | 6 % | 43.008 | 29.233 | 29.233 | no |

**Desde el 2009-11-13** (17,2 años, sin la crisis; bolsa `EUNL_DE`). Capital final real y, entre paréntesis, mínimo real, en EUR. Tampoco se agota ninguna:

| Cartera | 3 % | 4 % | 5 % | 6 % |
|---|---:|---:|---:|---:|
| 100 % bolsa mundial | 379.818 (97.803) | 338.416 (96.904) | 297.013 (95.123) | 255.611 (93.342) |
| 60/40 (renta fija corta) | 168.700 (96.372) | 141.676 (94.542) | 114.651 (92.711) | 87.626 (83.765) |
| 40/60 (renta fija corta) | 107.096 (95.023) | 85.155 (83.002) | 63.215 (63.215) | 41.273 (41.273) |
| 40/60 (todos los plazos) | 123.582 (95.068) | 101.689 (93.050) | 79.794 (79.794) | 57.900 (57.900) |
| Cartera Permanente | 134.177 (100.928) | 110.860 (97.996) | 87.543 (82.419) | 64.225 (64.225) |

- **Retirar en plena crisis duele aunque no agote el capital**: el 100 % bolsa bajó a 53.000 EUR reales en marzo de 2009 y el 60/40, a 72.000.
- **No agotarse no es conservar el dinero.** Desde 2008 y con el 4 %, el 40/60 con renta fija corta acaba con 64.089 EUR reales, un 36 % menos, y aún quedarían años por pagar.
- **Tasa máxima que aguantó**: desde 2008, 7,3 % la bolsa, 7,0 % el 60/40, 6,5 % el 40/60 con renta fija corta y 7,1 % con todos los plazos; desde 2009, 12,2 %, 9,2 %, 7,9 % y 8,6 %, y 8,8 % la Cartera Permanente. **No sirve para planificar**: es una sola historia por muestra, buena, más corta que una jubilación, y gasta hasta el último euro.

#### Un modelo para 25 años

Los datos no cubren 25 años. Se completan con **10.000 trayectorias** hechas con bloques de 12 meses seguidos de rentabilidades mensuales **reales**, elegidos al azar y con los mismos meses para todas las patas (semilla fija). Tres versiones:

- **Tal cual**: desde 2008, la bolsa rindió un 7,9 % real anual, la deuda de todos los plazos un 0,0 % y la corta un −0,8 %.
- **Prudente**: se resta una cantidad fija cada mes para que la bolsa rinda un 4 % real y **todas las demás patas, un 0 %**: ni los plazos largos ni el oro reciben un premio. Las oscilaciones no cambian. En la renta fija corta esto *mejora* lo que ocurrió (−0,8 %).
- **Prudente estricta**: igual, pero ninguna pata mejora su resultado histórico.

**Porcentaje de trayectorias que se agotan antes de 25 años** (bloques de 2008-02 a 2026-11):

| Cartera | Versión | 3 % | 4 % | 5 % | 6 % |
|---|---|---:|---:|---:|---:|
| 100 % bolsa mundial | Tal cual | 0,4 | 2,0 | 5,9 | 13,4 |
| | **Prudente** | **4,2** | **13,2** | **28,7** | **46,1** |
| 60/40 (renta fija corta) | Tal cual | 0,0 | 1,9 | 11,3 | 33,9 |
| | **Prudente** | **1,0** | **11,0** | **38,2** | **70,7** |
| | Prudente estricta | 1,7 | 14,4 | 44,7 | 76,4 |
| 40/60 (renta fija corta) | Tal cual | 0,0 | 3,1 | 27,9 | 71,7 |
| | **Prudente** | **0,2** | **11,9** | **55,2** | **90,8** |
| | Prudente estricta | 0,9 | 20,0 | 69,4 | 95,7 |
| 40/60 (todos los plazos) | Tal cual | 0,3 | 5,2 | 24,0 | 55,5 |
| | **Prudente** | **2,3** | **18,9** | **53,5** | **83,9** |

En las filas que faltan, la versión estricta coincide con la prudente.

**Capital real a los 25 años en el percentil 10** (EUR; una de cada diez trayectorias acaba peor; 0 = agotado):

| Cartera | Tal cual: 3 % | 4 % | 5 % | 6 % | Prudente: 3 % | 4 % | 5 % y 6 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 % bolsa mundial | 129.846 | 81.424 | 31.506 | 0 | 21.924 | 0 | 0 |
| 60/40 (renta fija corta) | 72.066 | 35.013 | 0 | 0 | 27.528 | 0 | 0 |
| 40/60 (renta fija corta) | 45.287 | 13.803 | 0 | 0 | 25.756 | 0 | 0 |
| 40/60 (todos los plazos) | 43.754 | 11.992 | 0 | 0 | 16.600 | 0 | 0 |

**Cartera Permanente**, que solo se puede calcular con datos desde 2009-12 (17 bloques independientes). Al 3, 4, 5 y 6 % se agota:

| Versión | Cartera Permanente | 60/40 (renta fija corta), mismos datos | 40/60 (renta fija corta), mismos datos |
|---|---:|---:|---:|
| Tal cual | 0,1 / 1,7 / 13,2 / 40,7 % | 0,0 / 0,1 / 1,5 / 12,0 % | 0,0 / 0,6 / 13,2 / 55,9 % |
| **Prudente** | **3,2 / 25,2 / 64,1 / 90,4 %** | **0,3 / 7,4 / 38,2 / 77,7 %** | **0,2 / 10,6 / 59,3 / 95,1 %** |
| Prudente estricta | 5,4 / 34,3 / 73,7 / 94,1 % | 0,6 / 12,9 / 50,8 / 85,7 % | 1,0 / 25,4 / 81,8 / 99,1 % |

Su percentil 10 con la versión prudente es de 11.608 EUR reales al 3 % y 0 desde el 4 %. El resultado de la Cartera Permanente depende sobre todo del oro, que rindió un 6,7 % real anual en ese periodo y aquí se supone que deja de hacerlo.

**Cómo leerlo**

- **Es el resultado de un modelo, no la probabilidad real de quedarse sin dinero.** Detrás de 10.000 trayectorias solo hay unos **19 bloques independientes** de 12 meses. Más trayectorias no añaden información.
- **Hereda un periodo bueno.** La versión tal cual supone que la bolsa seguirá rindiendo casi un 8 % real. Para planificar, mejor la prudente. Y ninguna versión incluye crisis peores que las de 2008-2026; los bloques cortos tampoco reproducen décadas malas seguidas.
- **Entre el 3 % y el 4 % está el salto**: con renta fija corta, de cerca del 1 % al 11-12 % (hasta el 20 % en la versión estricta). Por encima del 4 %, el modelo prudente se agota demasiado a menudo.
- **Menos bolsa no siempre es más seguro al retirar.** Con el 3 %, el 40/60 es el que menos se agota. Con el 4 % empata con el 60/40 y con el 5 % sale peor: sin rentabilidad suficiente, el dinero se acaba. No he probado menos del 40 % en bolsa, pero esto no da un motivo para bajar de ahí después de los 67.
- **Si la jubilación durase 20 años**, con la versión prudente el 4 % se agotaría en el 1,7 % (60/40) y el 0,7 % (40/60) de las trayectorias, ambas con renta fija corta.

#### Qué renta mensual supone

Renta **bruta**, antes de impuestos, en euros de hoy, sobre el capital real mediano de §3.7 a los 67 (50.000 EUR iniciales, sin aportaciones):

| Retirada anual | 60/40 con renta fija corta (77.379 EUR) | Glide path con renta fija corta (71.203 EUR) |
|---|---:|---:|
| **3 %** | **193 EUR al mes** | **178 EUR al mes** |
| 4 % | 258 | 237 |
| 5 % | 322 | 297 |
| 6 % | 387 | 356 |

- Son medianas de un periodo bueno: el capital a los 67 puede ser bastante menor. En la peor ventana de §3.7 fueron 67.130 y 61.869 EUR reales.
- **Retirar cada mes sale caro en comisiones** con cantidades pequeñas. Vender dos ETFs al mes con el mínimo de 3 EUR por orden son 72 EUR al año. Retirar cada trimestre lo dejaría en 24 EUR.

**Limitaciones**: sin impuestos (ver más abajo), horquilla ni otras rentas; el mínimo de 3 EUR se mantiene en euros reales en el modelo; el colchón de 3-5 años de retiradas de «Qué haría yo» no se ha simulado; y no se contempla recortar el gasto en años malos, que es lo que más ayudaría.

### Fondos o ETFs: qué cambia con la fiscalidad española

*Normativa consultada el 2026-12-26; IRPF de territorio común (País Vasco y Navarra tienen reglas propias). No es asesoramiento fiscal ni financiero.*

**Para esta cartera, la ventaja fiscal de los fondos es pequeña: entre 0 y unos 170 € si se vende todo a los 67, y entre unos 200 y 1.100 € si se retira poco a poco durante 20 años** (medianas, 50.000 € iniciales). Rebalancear con ETFs adelanta impuestos, pero casi todo lo que se paga antes se deja de pagar después.

- **Preferencia: fondos indexados traspasables**, si sus gastos son parecidos a los de los ETFs. No pierden en fiscalidad, evitan declarar ventas cada año y permiten cambiar de estrategia sin pasar por Hacienda.
- **Los gastos pesan tanto o más.** Pagar 0,10 puntos más al año cuesta unos 470-550 € en 9 años. Un fondo caro anula la ventaja.
- **No compensa** cambiar de ETFs a fondos vendiendo con muchas ganancias solo por este motivo.

#### Reglas vigentes

| Cuestión | Fondo traspasable | ETF |
|---|---|---|
| Cambiar de un producto a otro | No tributa: conserva coste y fecha de compra [1][2] | Tributa la ganancia, también en ETFs extranjeros desde 2022 [3] |
| Vender para cobrar | Tributa la ganancia; salen primero las participaciones más antiguas (FIFO) [1] | Igual |
| Retención al vender | 19 % de la ganancia [1] | Sin retención con carácter general; se paga en la declaración *(sin verificar en fuente oficial)* |
| Pérdidas | Compensan ganancias, y las sobrantes, los 4 años siguientes [1] | Igual |
| Fallecimiento | La ganancia acumulada no paga IRPF; puede haber Impuesto de Sucesiones [4] | Igual |

**Tipos del ahorro:** 19 % hasta 6.000 €, 21 % hasta 50.000 €, 23 % hasta 200.000 €, 27 % hasta 300.000 € y 30 % desde ahí. La Agencia Tributaria publica la escala de 2025 [5]; para 2026, una guía de noviembre recoge la misma [6].

**Para que un traspaso no tribute** [1][2]:

- El dinero va de un fondo a otro sin pasar por tu cuenta. La orden se da en la entidad de destino.
- Un fondo extranjero debe estar registrado en la CNMV y operarse a través de una entidad comercializadora registrada.
- Ni el origen ni el destino pueden ser un ETF.

**Interactive Brokers.** No he encontrado confirmación oficial de que haga traspasos sin tributar para residentes en España; un usuario indicó en 2022 que no. Para fondos, pregúntalo por escrito o usa una entidad española. Además, con valores en el extranjero por más de 50.000 € a 31 de diciembre puede haber que presentar el modelo 720 [7].

#### Cuánto queda después de impuestos

**Método.** 1.000 trayectorias simuladas, las mismas para los dos vehículos. 50.000 € a los 58, rebalanceo anual y venta total a los 67, o retirada durante 20 años con un 40 % en bolsa. Con ETFs, cada venta tributa por FIFO y el impuesto sale de la cartera. La ventaja es lo que cobra de más quien usa fondos.

- **Prudente:** bolsa 6 % anual, renta fija corta 2 %.
- **Alto:** bolsa 10 %, renta fija corta 2 %.

| Cartera y salida | Prudente: neto con fondos | Ventaja de los fondos | Alto: neto con fondos | Ventaja de los fondos |
|---|---:|---:|---:|---:|
| 60/40, venta total | 66.170 € | 5 € | 78.905 € | 9 € |
| Glide path, venta total | 65.020 € | −2 € | 75.726 € | 1 € |
| 60/40, venta total y otras ganancias* | 66.050 € | 58 € | 78.785 € | 101 € |
| Glide path, venta total y otras ganancias* | 64.900 € | 66 € | 75.606 € | 167 € |
| 60/40, retirada en 20 años | 88.980 € | 278 € | 124.710 € | 601 € |
| Glide path, retirada en 20 años | 87.585 € | 305 € | 119.587 € | 874 € |
| Glide path, retirada y otras ganancias* | 86.657 € | 341 € | 118.034 € | 1.061 € |

\* Con 6.000 € de otras ganancias del ahorro cada año. En la retirada, el neto es la suma nominal de lo cobrado en 20 años. Cada columna es una mediana calculada por separado.

- **Por qué se compensa.** El glide path con ETFs paga unos 760 € (prudente) o 1.480 € (alto) antes de los 67. Esas ventas suelen tributar al 19 %. Con fondos, toda la ganancia aflora junta al final y una parte sube al 21 %.
- **El caso desfavorable.** En una de cada diez trayectorias, la ventaja en la retirada supera unos 1.000-1.400 € (prudente) o 1.900-3.400 € (alto).
- **Aportar reduce las ventas.** Con 3.000 € al año dirigidos a lo que esté por debajo de su peso, el impuesto previo del 60/40 baja de 493 a 245 € (prudente).

#### Productos y gastos

| Pata | Fondo | Gastos | ETF usado en la simulación en euros | Gastos |
|---|---|---:|---|---:|
| Bolsa mundial | Fidelity MSCI World, IE00BYX5NX33 [8] | 0,12 % | EUNL, IE00B4L5Y983 [9] | 0,20 % |
| Renta fija corta | Vanguard Global Short-Term Bond, cubierto a euros, IE00BH65QK91 [10] | 0,15 % | DBXP, LU0290356871 [11] | 0,10 % |
| **60/40** | | **0,13 %** | | **0,16 %** |

- Los fondos de renta fija no son equivalentes: el de Vanguard lleva bonos de todo el mundo, públicos y privados, y el ETF solo deuda pública de la zona euro a 1-3 años. No he encontrado un fondo indexado barato equivalente al ETF.
- Son ejemplos para comparar gastos, no una recomendación de compra. Un artículo de diciembre indica que MyInvestor no cobra custodia, compraventa ni traspaso en fondos, y un 0,12 % por operación en ETFs (mínimo 1 €) [12]. Confirma las tarifas y la disponibilidad antes de contratar.
- **Un ETF mixto** evita vender para rebalancear, porque lo hace por dentro. Vanguard LifeStrategy 60 (IE00BMVB5P51) cuesta un 0,25 % [13], pero no sigue el glide path ni invierte solo en renta fija corta.

#### Dos novedades que pueden pesar más que esta elección

1. **Cuenta Financia Europa** (Real Decreto-ley 29/2026). Las ganancias no tributan hasta retirar. Con más de cinco años de antigüedad, quedan exentos los primeros 10.000 € de ganancia y el 20 % del resto [14]. Esos 10.000 € ahorrarían hasta 1.980 € con los tipos actuales, si no hay otras ganancias.
   - **Aún no se puede contratar**: falta una orden ministerial, sin fecha.
   - Los fondos y ETFs deben tener al menos un 70 % en activos europeos [15]. Un fondo de bolsa mundial no cumple.
   - Solo admite dinero nuevo. Obligaría a concentrar parte de la bolsa en Europa.
2. **Renta vitalicia a partir de los 65.** La ganancia de vender cualquier bien queda exenta si lo obtenido se destina en seis meses a una renta vitalicia, con un máximo de 240.000 € [16]. A cambio, se pierde la disponibilidad del dinero.

#### Limitaciones de este cálculo

- Las rentabilidades son supuestos, no previsiones. Los tipos se mantienen fijos durante casi 30 años, algo improbable.
- No incluye comisiones de compraventa, diferencias de gastos, mínimo personal, regla de recompra ni retenciones.
- No he podido leer el artículo 94 de la Ley del IRPF en el BOE. Las reglas de traspaso salen de la CNMV y la Agencia Tributaria; los requisitos de los fondos extranjeros, de una guía privada.
- Antes de mover dinero, conviene confirmarlo con un asesor fiscal.

#### Fuentes de esta sección

1. [CNMV, guía de fiscalidad de los fondos de inversión 2026](https://www.cnmv.es/DocPortal/Publicaciones/Guias/GuiaFiscalidadFondosInversion2026.pdf)
2. [Guía Fiscal, requisitos del traspaso](https://guiafiscal.es/inversiones/fondos-de-inversion-fiscalidad-2026-guia/)
3. [Agencia Tributaria, ETFs desde 2022](https://sede.agenciatributaria.gob.es/Sede/irpf/novedades-impuesto/novedades-normativa/ley-medidas-prevencion-lucha-contra-fiscal.html)
4. [Agencia Tributaria, transmisiones por fallecimiento](https://sede.agenciatributaria.gob.es/Sede/ayuda/manuales-videos-folletos/manuales-practicos/irpf-2024/c11-ganancias-perdidas-patrimoniales/concepto/delimitacion-negativa/transmisiones-lucrativas-causa-muerte-contribuyente.html)
5. [Agencia Tributaria, escala estatal del ahorro](https://sede.agenciatributaria.gob.es/Sede/ayuda/manuales-videos-folletos/manuales-practicos/irpf-2025/c15-calculo-impuesto-determinacion-cuotas-integras/gravamen-base-liquidable-ahorro/gravamen-estatal.html) (es la mitad del tipo total)
6. [Rankia, repaso fiscal de fin de 2026](https://www.rankia.com/blog/gestion-patrimonial-asset-allocation/7556734-checklist-fiscal-fin-ano-2026-que-revisar-antes-31-diciembre)
7. [Agencia Tributaria, límite del modelo 720](https://sede.agenciatributaria.gob.es/Sede/todas-gestiones/impuestos-tasas/declaraciones-informativas/modelo-720-decla_____sobre-bienes-derechos-extranjero_/preguntas-frecuentes/forma-calcular-limite-que-obliga-declarar.html)
8. [Rankia, fondos indexados](https://www.rankia.com/blog/etf/5454741-mejores-fondos-indexados-para-invertir-espana)
9. [justETF, EUNL](https://www.justetf.com/en/etf-profile.html?isin=IE00B4L5Y983)
10. [Vanguard, ficha del fondo de corto plazo](https://fund-docs.vanguard.com/Global_Short-Term_Bond_Index_Fund_9262_EUR_ES_INT_IRISH.pdf)
11. [justETF, DBXP](https://www.justetf.com/en/etf-profile.html?isin=LU0290356871)
12. [Rankia, MyInvestor](https://www.rankia.com/blog/fondos-inversion/4586658-myinvestor-analisis-opiniones)
13. [Vanguard, LifeStrategy 60](https://fund-docs.vanguard.com/LifeStrategy_60_Equity_UCITS_ETF_EUR_Accumulating_9494_EU_INT_EN.pdf)
14. [Agencia Tributaria, Real Decreto-ley 29/2026](https://sede.agenciatributaria.gob.es/Sede/irpf/novedades-impuesto/novedades-normativa-2026/real-decreto-ley-29-2026.html)
15. [Texto del Real Decreto-ley 29/2026](https://www.congreso.es/constitucion/ficheros/leyes_espa/rdl_029_2026.pdf)
16. [Agencia Tributaria, folleto para mayores de 65 años](https://sede.agenciatributaria.gob.es/static_files/Sede/Biblioteca/Folleto/Renta_2024/Mayores_65_Renta_2024.pdf)

Cálculo: `python work/estrategias/fiscalidad_fondos_etf.py --escenario prudente` (o `alto`); no usa datos de Qlib. Pruebas en `test_fiscalidad_fondos_etf.py`.

### Lo que cambiaría la conclusión (y no sé)
- Gastos previstos y pensión pública; otros ahorros e inmuebles; si se piensa retirar antes de los 67 (qué dato hace falta, en §6).
- Tolerancia real al riesgo: ¿qué harías si la cartera cae un 25 %?
- Situación fiscal y si los 50.000 € están ya en un vehículo concreto (plan de pensiones, cuentas, fondo).
- Horizonte de retirada: la cartera debe financiar 20-25 años de vida tras la jubilación.

---

## 5. Limitaciones del análisis

- **Muestra sesgada**: 2007-2026 fue una etapa excepcional para la bolsa americana (10 % anual nominal!) y para el oro (8,9 %). Los retornos futuros no tienen por qué parecerse.
- **En euros hay poca historia**: §3.7 confirma la conclusión sobre renta fija corta, pero con una sola ventana de 9 años sin solape (dos si se empieza en 2008).
- **Solo hasta los 67**: las comparaciones de §3 no simulan las retiradas posteriores, que es donde el riesgo de secuencia pesa más. Se estudian aparte, en §4.
- **La retirada a 25 años es un modelo**: reordena unos 19 bloques independientes de 12 meses de un periodo bueno. Sus porcentajes no son probabilidades reales y dependen de los supuestos (4 % real para la bolsa y 0 % para el resto en la versión prudente).
- **La cobertura de divisa se ha medido en un solo periodo**, con el dólar al alza (§3.8).
- **En dólares**: las secciones 3.1 a 3.6, 3.9 y la primera simulación de retirada usan activos estadounidenses (SPY/TLT/BIL/SHY/GLD).
- **No incluido** en las comparaciones de §3: horquilla de compra-venta (sensibilidad en §3.9), impuestos (se estiman aparte en §4), costes de los fondos, y el coste de gestión de los ETFs.
- **Proxies**: el PP original no usaba ETFs (no existían) sino bonos y oro directos. Sustituir `BIL` (letras del Tesoro) por `SHY` (1-3 años) apenas cambia el resultado (§3.9).
- **2026 parcial** (hasta el 15-12) y **2007 parcial** (desde el 30-05).
- **CPI mensual**: la rentabilidad real se compara con la inflación del mes de inicio y del mes final.

---

## 6. TODO — lo que queda pendiente

### Lo que depende de Toni

- [ ] **Preguntar a Interactive Brokers, por escrito, si hace traspasos de fondos sin tributar** para residentes en España. Si no los hace, buscar una entidad española para los fondos.
- [ ] **Consultar a un asesor financiero registrado** antes de mover dinero o cambiar la cartera.
- [ ] **Consultar a un asesor fiscal** antes de mover dinero: traspasos, retenciones, modelo 720 y en qué vehículo están hoy los 50.000 €.
- [ ] **Gastos previstos desde los 67**: cuánto se gasta al mes, en euros de hoy, separando lo imprescindible de lo que se podría recortar en un año malo.
- [ ] **Pensión pública estimada**: importe mensual bruto y edad a la que se cobra completa. Se puede consultar en el simulador oficial de la Seguridad Social (portal «Tu Seguridad Social»).
- [ ] **Otros ahorros e ingresos**: planes de pensiones, cuentas, inmuebles, alquileres y deudas pendientes; y cuánto se puede aportar al año hasta los 67.

Con los gastos y la pensión se calcula lo que falta cada mes. Ese dato dice qué tasa de retirada hace falta y si el capital previsto llega; hasta entonces, las tablas de §4 son orientativas.

### Lo demás

**Pendiente**

- [ ] **Recurrente: actualizar las cifras con datos nuevos.** Comprobado el 2026-12-26: `us_data` llega al 2026-12-24 y `eu_etf_data`, al 2026-12-23. Son solo unos días más que los usados aquí (hasta el 2026-12-16), así que no se han rehecho las cifras. Para hacerlo hay que cambiar `END` en `permanent_portfolio.py` y `comparar_estrategias_eur.py`.
- [ ] **Seguir la cuenta Financia Europa** (Real Decreto-ley 29/2026): el 2026-12-26 aún no se podía contratar.
- [ ] Aclarar la retención de dividendos de EE. UU. dentro de los ETFs UCITS.
- [ ] Opcional: simular el colchón de 3-5 años de retiradas y una retirada flexible, que se recorte en años malos.

**Hecho**

- [x] **Fase de retirada en euros** (`retirada_eur.py`, §4): desde 2008 ninguna cartera se agotó; a 25 años, el modelo prudente aconseja planificar con el 3 % y no con el 4 %.
- [x] **Cobertura de divisa** (§3.8): desde 2011, cubrir dio menos en las 82 ventanas, en buena parte porque el dólar subió. Se mantiene la bolsa sin cubrir.
- [x] **`SHY` en lugar de `BIL` y horquilla** (§3.9): apenas cambia nada. La horquilla es un supuesto, no un dato medido.
- [x] **Convenio de `$change`** (§2): sin usos incorrectos como retorno en `work/` y `scripts/`.
- [x] **Repetir en euros con ETFs UCITS** (`comparar_estrategias_eur.py`, §3.7): 60/40, glide path y PP, con bolsa mundial y europea. Confirma la conclusión en dólares.
- [x] **España: fondos o ETFs después de impuestos** (`fiscalidad_fondos_etf.py`, §4): la ventaja de los fondos es pequeña en esta cartera.
- [x] **Simulación del glide path** (60/40 → 40/60) frente a 60/40 fijo en ventanas de 9 años: hecha con `us_data` (128 ventanas). Resultado: −9.065 USD de mediana a favor del 60/40 fijo y **caída máxima sin mejora apreciable** (mediana 0,00 pp); el glide path gana en el 1,6 % de las ventanas. Detalle y conclusiones en §4; código en `work/estrategias/glide_path.py`, pruebas en `test_glide_path.py`, sección 11 del notebook ejecutada.
- [x] **Comparar todas las estrategias con el mismo método** (`comparar_estrategias.py`, §3.6), incluido el glide path hacia letras del Tesoro (`BIL`).
- [x] **Simular la fase de retirada** (67 años en adelante): hecha, sección 12 del notebook (100.000 USD, retirada mensual ajustada por CPI, rebalanceo anual, comisiones IBKR). Con el 4 % ninguna cartera se agota en 19,7 años; capital mínimo 45,6 k (SPY) frente a 92,6 k (PP); tasa máxima 6,9–7,8 % (cifra del periodo, no planificable). Detalle en §4.

---

## 7. Ficheros y referencias

| Fichero | Qué es |
|---|---|
| `work/estrategias/permanent_portfolio.py` | Script: datos, comisiones IBKR, simulación, métricas, CPI |
| `work/estrategias/permanent_portfolio.ipynb` | Notebook didáctico (13 secciones, tablas, 6 gráficos; la §12 es la fase de retirada) |
| `work/estrategias/glide_path.py` | Script: glide path 60/40 → 40/60 frente a 60/40 fijo en ventanas de 9 años (pruebas en `test_glide_path.py`) |
| `work/estrategias/comparar_estrategias.py` | Script: todas las estrategias con el mismo método (§3.6 y §3.9; pruebas en `test_comparar_estrategias.py`) |
| `work/estrategias/comparar_estrategias_eur.py` | Script: la misma comparación en euros con ETFs UCITS (§3.7 y §3.8; pruebas en `test_comparar_estrategias_eur.py`) |
| `work/estrategias/retirada_eur.py` | Script: fase de retirada en euros, histórica y con remuestreo (§4; pruebas en `test_retirada_eur.py`) |
| `work/estrategias/fiscalidad_fondos_etf.py` | Script: fondos traspasables frente a ETFs después de impuestos (§4; pruebas en `test_fiscalidad_fondos_etf.py`) |
| `work/estrategias/data/CPIAUCSL.csv` | CPI de FRED (cacheado; se descarga si falta) |
| `work/estrategias/data/CP0000ESM086NEST.csv`, `CP0000EZCCM086NEST.csv` | IPCA de España y de la zona euro, de Eurostat a través de FRED (ídem) |
| `~/.qlib/qlib_data/us_data` | Dataset de EE. UU. de QLib (SPY, TLT, BIL, SHY, GLD y miles de tickers más) |
| `~/.qlib/qlib_data/eu_etf_data` | ETFs UCITS de Xetra, en euros |
| `Universos_Qlib.md` | Catálogo de universos y datasets del proyecto |

---

*Documento generado el 2026-12-25 y ampliado el 2026-12-26 a partir del estado real del repositorio y de las
comprobaciones en vivo (precios, tarifas de IBKR, FRED). Cualquier decisión de inversión
requiere un asesor financiero registrado y, para la parte fiscal, un asesor fiscal.*

**Fuentes de §3.7**: [comisiones de IBKR](https://www.interactivebrokers.ie/en/pricing/commissions-stocks-europe.php) · [IPCA de España](https://fred.stlouisfed.org/series/CP0000ESM086NEST) y [de la zona euro](https://fred.stlouisfed.org/series/CP0000EZCCM086NEST) · [cambio del BCE](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip) · rentabilidad oficial de iShares: [MSCI World](https://www.ishares.com/uk/individual/en/products/251882/), [STOXX 600](https://www.ishares.com/de/privatanleger/de/produkte/251931/), [deuda euro](https://www.ishares.com/uk/individual/en/products/251740/), [1-3 años](https://www.ishares.com/uk/individual/en/products/251733/), [15-30 años](https://www.ishares.com/uk/individual/en/products/251735/) · ISIN de Xtrackers: [justETF](https://www.justetf.com/en/etf-profile.html?isin=LU0290356871). Consultadas el 2026-12-26.

**Fuentes de §3.8**: [ficha de iShares de `IBCH_DE`](https://www.ishares.com/uk/individual/en/products/251891/) (índice, gastos, bolsas y rentabilidad por años) · [Xtrackers cubierto, LU0659579733](https://www.justetf.com/en/etf-profile.html?isin=LU0659579733) · [IE000ONQ3X90](https://www.justetf.com/it/etf-profile.html?isin=IE000ONQ3X90) · [cambio del BCE](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip). Consultadas el 2026-12-26.
