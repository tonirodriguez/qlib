# Nivel 0: auditoría de los datos de EE. UU.

Dataset: `us_data`, con datos hasta el 24-12-2026. Periodo analizado: 2018-2026, salvo que se indique otro.
Cifras de `nivel0_auditoria_datos.py`, que solo lee.

**Conclusión:** los precios y dividendos de las empresas que existen hoy son fiables en lo comprobado. El dataset no vale para medir estrategias de selección de acciones en periodos largos, porque faltan muchas empresas desaparecidas.

## Test de respuesta conocida

Precio inventado con dos splits (2:1 y 3:1) y un 2 % de dividendo anual. La rentabilidad total impuesta era del 8,1293 % anual. Contando acciones sale 8,1293 %, y con un factor de ajuste también. Sin ajustar los splits saldría −11,4 %.

## Las cinco preguntas

### 1. ¿Qué son `$close` y `$factor`?

| Campo | Qué es | ¿Splits? | ¿Dividendos? |
|---|---|---|---|
| `$close` | Precio ajustado, dividido por el del primer día | Sí | **Sí** |
| `$close/$factor` | Precio de Yahoo | Sí | No |
| `$change` | Variación diaria de `$close/$factor` | Sí | **No** |

- `$factor` recoge los dividendos, pero no los splits. En el split 4:1 de Apple (31-08-2020) no cambió.
- Por eso `$close/$factor` **no siempre es el precio que se pagó ese día**. Apple cerró a 499,23 USD el 28-08-2020 y aquí figura 124,81.
- `$change` no coincide con la variación de `$close` en ninguno de los 29.343 días con dividendo comprobados.
- `^GSPC` no incluye dividendos (11,99 % anual). `SPY` sí (13,68 %).

**Por qué dos series del mismo activo difieren 2,64 puntos.** En las 292 empresas de `sp500_liquid`, con dividendos sale un 13,77 % anual y sin ellos un 11,14 %: 2,63 puntos. El dividendo es el 2,37 %. El resto aparece porque se reinvierte y también crece: 1,1114 × 1,0237 = 1,1377.

**Cuál usar:** `$close` para rentabilidades. `$close/$factor` para comparar con `^GSPC`. Para número de acciones o comisiones por acción en el pasado, ninguna de las dos si hubo splits después.

### 2. ¿Cuántos tickers tienen historia completa?

| 2018-2026 | Todo el dataset | Miembros del S&P 500 |
|---|---:|---:|
| Tickers | 16.018 | 714 |
| Historia completa | 4.416 | 542 |
| Completa, con huecos | 586 | 2 |
| Empiezan después | 7.885 | 50 |
| Terminan antes | 853 | 16 |
| Empiezan y terminan dentro | 1.818 | 9 |
| Sin datos | 460 | **95** |

En ese periodo hubo 213 altas y 215 bajas en la lista del S&P 500, contando los cambios de símbolo.

### 3. ¿Qué porcentaje de celdas son NaN?

El **8,5 %** de los días de cada miembro del S&P 500; desde el año 2000, el 29,2 %. Están concentrados **en tickers, no en fechas**: el 98,9 % corresponde a 113 símbolos casi vacíos. No hay ningún día suelto con una caída general de datos.

Esto importa porque un hueco repartido al azar solo añade ruido, mientras que un ticker vacío es una empresa que el backtest nunca puede comprar.

### 4. ¿Tiene `sp500.txt` sesgo de supervivencia?

**La lista, no. Los precios, sí.** La lista tiene unos 500 miembros en cada fecha, también los que salieron. Pero de los 738 símbolos que salieron, 564 no tienen precio de cuando eran miembros.

| Miembros con precio | 2000 | 2008 | 2018 | 2020 | 2022 | 2024 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tal como está | 43 % | 60 % | 83 % | 88 % | 92 % | 96 % | 99 % |
| Siguiendo los cambios de símbolo | 44 % | 64 % | 88 % | 92 % | 95 % | 97 % | 99 % |

La segunda fila une 37 símbolos antiguos con el actual: FB con META, UTX con RTX, BRK.B con BRK-B... Esos huecos **se pueden arreglar**; los demás necesitan otra fuente.

**Cuánto engaña usar la lista de hoy hacia atrás** (a partes iguales, rebalanceo diario):

| 2018-2026 | Rentabilidad anual |
|---|---:|
| Miembros de cada día que tienen precio | 12,4 % |
| Miembros de hoy, aplicados desde 2018 | 17,1 % |
| **Ganancia ficticia** | **4,8 puntos al año** |

Es orientativo: a la primera fila también le faltan empresas. Se excluyen cuatro series rotas (riesgo 3).

### 5. ¿Coincide el dividendo implícito con el real?

**Sí.** El implícito medio es del 1,99 % anual. Para el S&P 500 equiponderado, [ChartRow](https://chartrow.com/sp500-equal-weight/returns) da entre 1,6 % y 2,4 % según el año, con una media del 1,9 %.

| Dividendo por acción (USD) | 2019 | 2021 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| SPY, nuestros datos | 5,619 | 5,715 | 6,633 | 7,066 | 7,281 |
| SPY, [ChartRow](https://chartrow.com/quote/spy/dividends) | 5,62 | 5,72 | 6,63 | 7,07 | 7,28 |
| Coca-Cola, nuestros datos | 1,60 | 1,68 | 1,84 | 1,94 | 2,04 |
| Coca-Cola, [CompaniesMarketCap](https://www.companiesmarketcap.com/coca-cola/dividends/) | 1,60 | 1,68 | 1,84 | 1,94 | 2,04 |

## Tres riesgos concretos

1. **Faltan las empresas que desaparecieron.** Afecta a cualquier estrategia que elija acciones, sobre todo a las que compran valores castigados. `sp500_liquid` tiene el mismo defecto y la usan más de diez backtests de `work/estrategias`. *Qué hacer:* usar `sp500` con la composición de cada fecha, dar la cobertura junto a cada resultado y desconfiar de lo anterior a 2022, cuando ya hay más del 90 %.
2. **Mezclar series con y sin dividendos.** Comparar `$close` con `^GSPC` regala unos 2 puntos al año. *Qué hacer:* `$close` contra `SPY`, o `$close/$factor` contra `^GSPC`. No usar `$change` como rentabilidad total.
3. **Un símbolo no es una empresa.** FB y META son la misma y aquí están partidas. En más de 100 símbolos los precios empiezan después de que saliera del índice, y a menudo son de otra compañía. `PARA` (precios negativos en 2025), `CBE`, `TIE` y `EP` están rotas. *Qué hacer:* respetar las fechas de `sp500.txt`, unir los cambios de símbolo y excluir esas cuatro.

## Qué no se ha comprobado

- Los precios uno a uno contra otra fuente. De los saltos grandes solo se ha contrastado el de Moderna (+177 % el 19-08-2026), que [es real](https://www.inc.com/phil-rosen/stock-market-outlook-moderna-cancer-biotech-investment-shareholders/91393756).
- Si algún símbolo tiene precios de otra empresa mientras era miembro.
- El Nasdaq 100 y los datasets europeos.

## Cómo repetirlo

```bash
cd work/formacion/nivel0
python nivel0_auditoria_datos.py --sintetico   # solo el test
python nivel0_auditoria_datos.py               # todo, alrededor de un minuto
python -m pytest test_nivel0_auditoria_datos.py
```

## Para dar el nivel por superado

Intenta responder sin mirar arriba:

1. Una estrategia da un 13 % con `$close` y `^GSPC` da un 12 %. ¿Ha ganado al índice?
2. ¿Por qué es peor que falten 95 empresas enteras que un 8,5 % de celdas al azar?
3. ¿Por qué rellenar un hueco con el siguiente precio disponible (`bfill`) mete el futuro en el pasado?
