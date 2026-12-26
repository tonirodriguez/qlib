# Plan de Jubilación — tres estrategias comparadas y su lectura para 50.000 € a los 58 años

| Campo | Valor |
|---|---|
| Fecha | 2026-12-25 |
| Autor | QuantInvest Agent (para Toni Rodriguez) |
| Estado | **Borrador de análisis — no es asesoramiento financiero regulado** |
| Ámbito | `qlib/` — Cartera Permanente frente a 60/40 y S&P 500; inversor particular a 9 años de la jubilación |
| Código | `work/estrategias/permanent_portfolio.py` (script) · `work/estrategias/permanent_portfolio.ipynb` (notebook didáctico, con salidas y gráficos) |
| Datos | `~/.qlib/qlib_data/us_data` (EE. UU.) · CPI y tipo de cambio: FRED (ver §2) |
| Periodo | 2007-05-30 → 2026-12-15 (4.918 sesiones, 19,5 años) |

---

## 0. Resumen en cinco líneas

- Cartera Permanente (bandas 15-35 % + revisión anual): **6,67 % anual nominal / 4,03 % real**, volatilidad 7,5 %, Sharpe 0,90, caída máxima **−17 %**.
- 60/40 (SPY/TLT, rebalanceo anual, comisiones IBKR): **7,96 % anual**, volatilidad 10,9 %, Sharpe 0,76, caída máxima **−28 %**.
- 100 % SPY: **10,04 % anual / 7,31 % real**, volatilidad 19,7 %, Sharpe 0,58, caída máxima **−55 %**.
- Comisiones de IBKR: irrelevantes (~3 pb al año; 20 rebalanceos en 19,5 años).
- Para 50.000 € a 9 años de la jubilación: **no 100 % bolsa; no el PP puro; un 60/40 en euros con glide path** es la referencia sensata (ver §4).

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

### 60/40 clásica
`SPY` 60 % / `TLT` 40 %, **rebalanceo anual** con comisiones de IBKR. Es la referencia de cartera equilibrada.
(En el notebook hay además un 60/40 con pesos constantes rebalanceado a diario y sin costes: 8,15 % anual.)

### 100 % S&P 500
`SPY` comprado y mantenido (buy & hold), sin rebalanceo.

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

### Reproducir
```bash
cd qlib
.venv/bin/python work/estrategias/permanent_portfolio.py --cost fixed|tiered|lite
# o abrir work/estrategias/permanent_portfolio.ipynb y ejecutarlo entero (tiene salidas y 3 gráficos)
```

---

## 3. Resultados

### 3.1 Métricas (100.000 USD iniciales, 2007-05-30 → 2026-12-15)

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

### 3.6 Ventanas móviles de 9 años (58 → 67), 2007-2026

| Estrategia | Mediana | Peor | Mejor | Percentil 10 |
|---|---:|---:|---:|---:|
| PP | 5,8 % | 4,0 % | 9,0 % | 4,8 % |
| 60/40 | 9,4 % | 6,4 % | 14,1 % | 7,9 % |
| SPY | 13,5 % | 5,5 % | 19,4 % | 9,2 % |

Sobre 50.000 €, a 9 años y con los CAGR realizados:

| Estrategia | Nominal | Real (2,5 % inflación) |
|---|---:|---:|
| PP | ~89.000 € | ~71.000 € |
| 60/40 | ~100.000 € | ~81.000 € |
| SPY | ~118.000 € | ~94.000 € |

**Aviso**: los CAGR realizados de este periodo son sesgados al alza (bolsa americana y oro en un ciclo excepcional). Para planificar, no usar 10 % anual para la bolsa: 4-5 % real es una referencia prudente.

---

## 4. Análisis para la jubilación (58 años, ~50.000 €, 9 años hasta los 67)

> **No soy asesor financiero registrado. Esto es análisis cuantitativo, no una recomendación regulada.**

### Lo que manda a esta edad
No es "qué estrategia da más", es **cuánta caída se aguanta sin tocar el dinero** hasta la jubilación y **qué retirada** se necesita después.

- **100 % bolsa queda fuera**: una caída del 55 % (como 2008) a los 62 años no se recupera antes de empezar a retirar.
- **PP puro**: protege muy bien (−17 % máx.) pero su ~4 % real deja 50.000 € en ~71.000 € reales en 9 años; y destina 50 % a coberturas (oro y liquidez) que no son motor de rentabilidad. Razonable si la aversión al riesgo es muy alta o si hay más capital del que se necesita retirar.
- **60/40**: ~100.000 € nominales (~81.000 € reales) en 9 años, con −28 % de peor caída. A un 4 % de retirada son ~4.000 €/año: **es un complemento, no una pensión.** La pensión pública y las aportaciones de los 9 años que quedan pesan más que la elección de cartera: 2-3 k€/año aportados al 5 % añaden 25-30 k€.

### Qué haría yo
1. **Cartera de referencia: 60/40 en euros** (renta variable global en EUR + renta fija europea), no en dólares: la simulación en USD de este documento es una referencia, no una cartera invertible para un residente en euros (riesgo de divisa aleatorio: en este periodo el dólar se depreció un 21 %).
2. **Glide path**: bajar el peso de la bolsa de forma preestablecida, ~2 puntos al año, hasta ~40/60 a los 67, y **construir un colchón** de 3-5 años de retiradas en renta fija corta o liquidez en los últimos años (para no vender bolsa en un año malo).
3. **Seguir aportando** y no tocar el capital; revisar una vez al año, sin decisiones improvisadas.
4. **Fiscalidad y vehículo** antes de ejecutar: fondos (traspaso sin tributar en España) frente a ETFs (tributan en cada venta); retención de dividendos de EE. UU.; y que IBKR no permite traspasos de fondos españoles. Consultar a un asesor fiscal.

### Glide path propuesto (ejemplo)

| Edad | Bolsa | Bonos / liquidez |
|---|---:|---:|
| 58 (hoy) | 60 % | 40 % |
| 62 | 52 % | 48 % |
| 65 | 46 % | 54 % |
| 67 | 40 % | 60 % |
| 67+ | 40-45 % | 55-60 % (3-5 años de retiradas en renta fija corta) |

Variante a considerar (**"bond tent"**): subir el peso de bonos hasta ~70 % justo antes y durante los primeros años de jubilación (el momento de mayor riesgo de secuencia) y después volver a subir la bolsa.

### Comprobación con los datos: glide path frente a 60/40 fijo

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


### Lo que cambiaría la conclusión (y no sé)
- Gastos previstos y pensión pública; otros ahorros e inmuebles; si se piensa retirar antes de los 67.
- Tolerancia real al riesgo: ¿qué harías si la cartera cae un 25 %?
- Situación fiscal y si los 50.000 € están ya en un vehículo concreto (plan de pensiones, cuentas, fondo).
- Horizonte de retirada: la cartera debe financiar 20-25 años de vida tras la jubilación.

---

## 5. Limitaciones del análisis

- **Muestra sesgada**: 2007-2026 fue una etapa excepcional para la bolsa americana (10 % anual nominal!) y para el oro (8,9 %). Los retornos futuros no tienen por qué parecerse.
- **Todo en dólares**: SPY/TLT/BIL/GLD son activos estadounidenses; no hay simulación en euros con instrumentos europeos (ver TODO).
- **No incluido**: horquilla de compra-venta, impuestos, costes de los fondos, y el coste de gestión de los ETFs.
- **Proxies**: el PP original no usaba ETFs (no existían) sino bonos y oro directos. `BIL` (letras del Tesoro) podría sustituirse por `SHY` (1-3 años, existe desde 2002 y da algo más de rentabilidad y duración).
- **2026 parcial** (hasta el 15-12) y **2007 parcial** (desde el 30-05).
- **CPI mensual**: la rentabilidad real se compara con la inflación del mes de inicio y del mes final.

---

## 6. TODO — lo que queda pendiente

- [ ] **Repetir con datos globales y europeos**: usar `eu_etf_data` (40 ETFs: 20 Europa / 20 global) y `eu600_data` (STOXX 600 con composición PIT) cuando estén sincronizados en esta máquina; construir el PP y el 60/40 **en euros** con instrumentos UCITS.
- [ ] **Simular en euros**: descargar y guardar `DEXUSEU` (USD/EUR) en `work/estrategias/data/` y calcular retornos en EUR y el efecto divisa; evaluar cobertura (EUR-hedged) para la parte de bolsa y bonos.
- [ ] **España: fondos, traspasos y fiscalidad** — fondos vs ETFs (traspaso sin tributar en España frente a tributar en cada venta), retención de dividendos de EE. UU. (W-8BEN 15 %), ETFs UCITS irlandeses de acumulación, y que IBKR no ofrece traspasos de fondos españoles. **Consultar asesor fiscal.**
- [x] **Simulación del glide path** (60/40 → 40/60) frente a 60/40 fijo en ventanas de 9 años: hecha con `us_data` (128 ventanas). Resultado: −9.065 USD de mediana a favor del 60/40 fijo y **caída máxima sin mejora apreciable** (mediana 0,00 pp); el glide path gana en el 1,6 % de las ventanas. Detalle y conclusiones en §4; código en `work/estrategias/glide_path.py`, pruebas en `test_glide_path.py`, sección 11 del notebook ejecutada.
- [ ] **Revisar el convenio de `$change`** en los datasets europeos (allí sí es retorno total) y en cualquier backtest que lo use como retorno.
- [ ] Probar `SHY` en lugar de `BIL` para la pata de liquidez y evaluar el coste de la horquilla.
- [ ] Actualizar los resultados cuando el dataset `us_data` se refresque (hoy llega al 2026-12-16).
- [ ] **Verificar con un asesor financiero registrado** antes de ejecutar ningún cambio de cartera.

---

## 7. Ficheros y referencias

| Fichero | Qué es |
|---|---|
| `work/estrategias/permanent_portfolio.py` | Script: datos, comisiones IBKR, simulación, métricas, CPI |
| `work/estrategias/permanent_portfolio.ipynb` | Notebook didáctico (12 secciones, tablas, 5 gráficos) |
| `work/estrategias/glide_path.py` | Script: glide path 60/40 → 40/60 frente a 60/40 fijo en ventanas de 9 años (pruebas en `test_glide_path.py`) |
| `work/estrategias/data/CPIAUCSL.csv` | CPI de FRED (cacheado; se descarga si falta) |
| `~/.qlib/qlib_data/us_data` | Dataset de EE. UU. de QLib (SPY, TLT, BIL, GLD y 15.480 tickers más) |
| `Universos_Qlib.md` | Catálogo de universos y datasets del proyecto |

---

*Documento generado el 2026-12-25 a partir del estado real del repositorio y de las
comprobaciones en vivo (precios, tarifas de IBKR, FRED). Cualquier decisión de inversión
requiere un asesor financiero registrado y, para la parte fiscal, un asesor fiscal.*
