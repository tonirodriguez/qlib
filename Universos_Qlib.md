# Universos de datos en Qlib

Todos los universos del proyecto: qué contienen, para qué sirven, qué limitaciones tienen y cómo se actualizan. Los datos son diarios.

- **Futuros, ETFs y EURO STOXX 50:** los construye `scripts/build_extra_universes.py` con datos de Yahoo. Cifras de la descarga del 24-12-2026; ETFs, del 26-12-2026.
- **Criptomonedas:** el mismo script las guarda en la misma estructura, a partir de los CSV de `work/crypto`.
- **EE. UU.:** ya existía. Se documenta a partir de los ficheros y notas del repo, con la fecha de cada cifra.

## 1. Resumen

| Dataset (en `~/.qlib/qlib_data/`) | Lista para `D.instruments()` | Nº | Contenido | ¿Backtest? |
|---|---|---|---|---|
| `futures_data` | `all` | 38 | Todos los futuros | No |
| | `fut_equity`, `fut_rates`, `fut_energy`, `fut_metals`, `fut_agri`, `fut_fx` | 4, 5, 5, 5, 13, 6 | Por grupo | No |
| `eu_etf_data` | `all` | 47 | Todos los ETFs | Sí |
| | `etf_europe` | 25 | Invierten en Europa | Sí |
| | `etf_global` | 22 | Invierten en todo el mundo | Sí |
| `eu_stock_data` | `eurostoxx50_pit` | 88 | En cada fecha, solo los miembros de ese día | **Sí: es la que hay que usar** |
| | `eurostoxx50_ever` | 88 | Todas las que han pasado por el índice desde 2000, en continuo | Solo para analizar y entrenar |
| | `eurostoxx50` | 50 | Las 50 actuales, con todo su histórico | Solo para uso actual |
| `eu600_data` | `stoxx600_pit` | 804 | STOXX Europe 600: en cada fecha, los miembros de ese día. Desde oct. 2015 | **Sí, evaluando desde 2020** |
| | `stoxx600_liquid` | 514 | De ellos, los 300 más negociados en los tres meses anteriores | Sí, evaluando desde 2020 |
| | `stoxx600_ever` | 806 | Todas las que han pasado por el índice desde oct. 2015, en continuo | Solo para analizar y entrenar |
| | `stoxx600` | 599 | Las actuales, con todo su histórico | Solo para uso actual |
| `us_data` | `sp500` | 1.241 (dic. 2026) | S&P 500 con su composición histórica | Sí, con reservas (faltan datos de un tercio) |
| | `nasdaq100` | Sin comprobar | Nasdaq 100 con su composición histórica | Sí, con reservas |
| | `sp500_liquid` | 292 | S&P 500 filtrado por liquidez, lista fija | No: sesgo de supervivencia |
| | `sp150_smoke`, `sp80_smoke` | 150, 80 | Pruebas rápidas con poca memoria | No |
| | `tech_giants_universe` | 3 | Apple, Microsoft y Meta | No |
| | `all` | 13.122 (oct. 2026) | Todo el mercado, con microempresas | No |
| `crypto_data` | `crypto`, `all` | 9 | Criptomonedas en dólares | Solo exploratorio |

## 2. Restricciones generales

Valen para `futures_data`, `eu_etf_data` y `eu_stock_data`. Las de EE. UU. y criptomonedas están en sus apartados.

- **Un dataset por proceso.** No se pueden mezclar en el mismo `qlib.init()`: tienen calendarios y divisas distintos.
- **Fuera de `us_data`.** La actualización de EE. UU. no los toca, ni al revés.
- **Símbolos.** Los caracteres `.`, `=` y `-` pasan a `_`: `SAN.MC` es `SAN_MC` y `ES=F` es `ES_F`.
- **Campos.** `$open`, `$high`, `$low`, `$close`, `$volume`, `$factor` y `$change`. No hay `$vwap`, así que `VWAP0` de Alpha158 queda vacío.
- **Precios ajustados** por dividendos y splits. El precio sin ajustar es `$close/$factor`.
- **Solo sesiones cerradas.** Nunca se incluye el día en curso.
- **`region="us"`** en `qlib.init()`: evita los lotes de 100 y los límites diarios del mercado chino.
- **Yahoo no es una fuente profesional.** Se han revisado los saltos diarios de más del 40 %. Puede haber errores menores sin detectar.

## 3. Futuros (`futures_data`)

Histórico desde septiembre de 1998, según el contrato.

**Restricciones:**

- **No usar para backtests.** Son contratos continuos sin ajustar: el salto al cambiar de vencimiento parece rentabilidad y no lo es.
- Qlib los trata como acciones: no aplica margen, multiplicador ni coste de renovación.
- Solo hay futuros que Yahoo publica, casi todos de EE. UU. No están Euro Stoxx 50, DAX ni Bund.
- **Cacao (`COCO_L`):** es un ETC de Londres, no un futuro, porque Yahoo no da el histórico de `CC=F`. Empieza en 2009, ya incluye la renovación de contratos y no es comparable con el resto.
- **Paladio (`PA_F`):** usar solo desde marzo de 2008.
- **Petróleo WTI (`CL_F`):** falta el 20-04-2020, cuando cerró en negativo.
- **Cotizan en centavos de dólar:** `ZC_F`, `ZW_F`, `KE_F`, `ZS_F`, `ZL_F`, `CT_F`, `KC_F`, `SB_F`, `LE_F`, `GF_F` y `HE_F`. No afecta a las rentabilidades.

### `fut_equity`: Índices bursátiles (4)

| Símbolo | Contrato |
|---|---|
| `ES_F` | E-mini S&P 500 |
| `NQ_F` | E-mini Nasdaq 100 |
| `YM_F` | Mini Dow |
| `RTY_F` | E-mini Russell 2000 |

### `fut_rates`: Tipos de interés (5)

| Símbolo | Contrato |
|---|---|
| `ZT_F` | Treasury 2 años |
| `ZF_F` | Treasury 5 años |
| `ZN_F` | Treasury 10 años |
| `ZB_F` | Treasury Bond |
| `UB_F` | Ultra Treasury Bond |

### `fut_energy`: Energía (5)

| Símbolo | Contrato |
|---|---|
| `CL_F` | Petróleo WTI |
| `BZ_F` | Petróleo Brent |
| `NG_F` | Gas natural |
| `HO_F` | Gasóleo (ULSD) |
| `RB_F` | Gasolina RBOB |

### `fut_metals`: Metales (5)

| Símbolo | Contrato |
|---|---|
| `GC_F` | Oro |
| `SI_F` | Plata |
| `HG_F` | Cobre |
| `PL_F` | Platino |
| `PA_F` | Paladio |

### `fut_agri`: Agricultura y ganadería (13)

| Símbolo | Contrato |
|---|---|
| `ZC_F` | Maíz |
| `ZW_F` | Trigo de Chicago |
| `KE_F` | Trigo de Kansas |
| `ZS_F` | Soja |
| `ZM_F` | Harina de soja |
| `ZL_F` | Aceite de soja |
| `CT_F` | Algodón |
| `KC_F` | Café |
| `SB_F` | Azúcar |
| `COCO_L` | Cacao (ETC WisdomTree) |
| `LE_F` | Ganado vivo |
| `GF_F` | Ganado de engorde |
| `HE_F` | Cerdo magro |

### `fut_fx`: Divisas (6)

| Símbolo | Contrato |
|---|---|
| `6E_F` | Euro |
| `6B_F` | Libra |
| `6J_F` | Yen |
| `6S_F` | Franco suizo |
| `6A_F` | Dólar australiano |
| `6C_F` | Dólar canadiense |

## 4. ETFs (`eu_etf_data`)

ETFs UCITS que cotizan en Xetra, todos en euros. Histórico desde enero de 2008 o desde que empezó a cotizar cada uno.

**Restricciones:**

- «Europeo» o «global» indica dónde invierte. Todos cotizan en Alemania.
- **Sesgo de supervivencia:** la lista se ha hecho con ETFs que existen hoy. No incluye los que cerraron.
- **Dividendos que faltan antes de 2013-2014.** Yahoo no trae los anteriores en los ETFs de reparto, así que su cierre ajustado y `$change` infravaloran la rentabilidad: `EXSA_DE` da un 9,62 % anual desde 2009 frente al 10,40 % oficial. Para periodos anteriores a 2015 usa uno de acumulación (`XSX6_DE`, `XGLE_DE`, `EUNL_DE`...).
  - Afectados: `EXSA_DE`, `EXS3_DE`, `EXV1_DE`, `EXV3_DE`, `EXV4_DE`, `EXV5_DE`, `EXV6_DE`, `EXH1_DE`, `EXH3_DE`, `EXH4_DE`, `EXH9_DE`, `EUNH_DE`, `EUN5_DE` e `IQQH_DE`.
- **`DBXW_DE`:** Yahoo da en dólares todo 2008 y dos tramos de 2014 y 2025; el script los pasa a euros con el cambio del BCE. El 21-12-2026 trae un cierre dudoso (+9,6 % en un día), sin corregir.
- **2008 sin volumen** en los ETFs que empiezan ese año: los precios pueden ser indicativos.
- **Inicios distintos:** varios son recientes. Comprueba que haya suficientes en el periodo que uses.
- Están en euros sin cubrir, salvo `EUNA_DE` e `IBCH_DE`: los globales incluyen el efecto del cambio de divisa.
- Algunos siguen el mismo índice o casi (`EUNL_DE`, `XDWD_DE` y `DBXW_DE`; `EXSA_DE`, `XSX6_DE` y `LYP6_DE`; `EUNH_DE` y `XGLE_DE`). No cuentan como diversificación.
- `4GLD_DE` es un ETC de oro, no un ETF.
- Referencia sugerida para los backtests: `XSX6_DE` (Europa; `EXSA_DE` solo desde 2014) o `EUNL_DE` (global).

### `etf_europe` (25)

| Símbolo | Qué sigue |
|---|---|
| `EXSA_DE` | STOXX Europe 600 |
| `XSX6_DE` | STOXX Europe 600 (Xtrackers, acumulación) |
| `LYP6_DE` | STOXX Europe 600 (Amundi) |
| `EUNK_DE` | MSCI Europe |
| `VGEU_DE` | FTSE Developed Europe |
| `SXR7_DE` | MSCI EMU |
| `SXRT_DE` | EURO STOXX 50 |
| `EXS1_DE` | DAX |
| `EXS3_DE` | MDAX |
| `ZPRX_DE` | MSCI Europe Small Cap Value |
| `EXV1_DE` | Europe 600 Bancos |
| `EXV3_DE` | Europe 600 Tecnología |
| `EXV4_DE` | Europe 600 Salud |
| `EXV5_DE` | Europe 600 Automóviles |
| `EXV6_DE` | Europe 600 Recursos básicos |
| `EXH1_DE` | Europe 600 Petróleo y gas |
| `EXH3_DE` | Europe 600 Alimentación y bebidas |
| `EXH4_DE` | Europe 600 Industria |
| `EXH9_DE` | Europe 600 Utilities |
| `EUNH_DE` | Deuda pública euro |
| `EUN5_DE` | Deuda corporativa euro |
| `XGLE_DE` | Deuda pública euro (Xtrackers, acumulación) |
| `DBXP_DE` | Deuda pública euro 1-3 años |
| `DBXG_DE` | Deuda pública euro 25+ años |
| `XEON_DE` | Monetario euro (tipo a un día) |

### `etf_global` (22)

| Símbolo | Qué sigue |
|---|---|
| `EUNL_DE` | MSCI World |
| `XDWD_DE` | MSCI World (Xtrackers) |
| `DBXW_DE` | MSCI World (Xtrackers Swap, desde 2008) |
| `IBCH_DE` | MSCI World (iShares, cubierto a EUR, desde 2011-03-24) |
| `VWCE_DE` | FTSE All-World |
| `IUSQ_DE` | MSCI ACWI |
| `IUSN_DE` | MSCI World Small Cap |
| `IS3Q_DE` | World Quality |
| `IS3R_DE` | World Momentum |
| `IS3S_DE` | World Value |
| `IQQ0_DE` | World Minimum Volatility |
| `XDWT_DE` | World Tecnología |
| `XDWH_DE` | World Salud |
| `IQQH_DE` | Energía limpia |
| `IS3N_DE` | Emergentes IMI |
| `EUNM_DE` | Emergentes |
| `SXR8_DE` | S&P 500 |
| `SXRV_DE` | Nasdaq 100 |
| `EUNN_DE` | Japón IMI |
| `SXR1_DE` | Pacífico sin Japón |
| `EUNA_DE` | Bonos globales (cubierto a EUR) |
| `4GLD_DE` | Xetra-Gold (oro, es un ETC) |

## 5. EURO STOXX 50 (`eu_stock_data`)

Han pasado 100 empresas por el índice desde el 01-01-2000: 50 siguen dentro, 38 salieron y tienen datos, y 12 desaparecieron y no los tienen.

### Qué lista usar

- **Entrenar y analizar:** `eurostoxx50_ever`. Cada empresa tiene su serie continua, también de cuando no estaba en el índice.
- **Backtest:** `eurostoxx50_pit`. Con cualquiera de las otras dos comprarías empresas antes de saber que llegarían al índice. Los indicadores sí pueden usar precios anteriores a la entrada.
- **Cartera actual:** `eurostoxx50`.

### Cobertura: miembros con datos, de 50, a cierre de año

| Años | Miembros con datos |
|---|---|
| 2000-2003 | 42-43 |
| 2004-2006 | 44-45 |
| 2007 | 48 |
| 2008-2026 | 50 |

### Restricciones

- **Antes de 2008 queda algo de sesgo de supervivencia**, por las 12 empresas sin precios.
- **Sin índice de referencia:** el dataset no incluye el EURO STOXX 50. `EXSA_DE` y `SXRT_DE` están en el de ETFs y no se pueden usar aquí como `benchmark`.
- **Varias bolsas:** el calendario es la unión de todas, así que hay huecos en los festivos de cada país.
- **La composición no se actualiza sola.** Tras cada revisión (septiembre, a veces antes) hay que añadir una línea a `STOXX_CHANGES`.
- **Fecha aproximada:** el relevo de Vivendi por Universal Music, en septiembre de 2021.

### Series obtenidas de otra fuente

| Empresa | Origen | Limitación |
|---|---|---|
| Ahold | Fráncfort (feb. 2004 a oct. 2008) y Nueva York (1999 a feb. 2004) | Sin volumen antes de oct. 2008 |
| Unibail | Fráncfort, de 2005 a abr. 2023 | Sin volumen en ese tramo |
| Unilever | Londres, de may. 1999 a dic. 2020 | Es la sociedad británica; en el índice estaba la holandesa. Sin volumen |
| CRH | Nueva York | Convertida de dólares a euros |
| Linde | Nueva York, desde el 31-10-2018 | Convertida a euros. Falta el primer mes en el índice |
| Shell | Nueva York, por Royal Dutch | Convertida a euros. Es la sucesora |
| Metro | Ceconomy, su sucesora legal | Negocio distinto al de entonces |
| Flutter | Nueva York, desde dic. 2015 | Convertida a euros. No cotizó en la Bolsa de Nueva York hasta enero de 2024: los precios anteriores vienen probablemente de un mercado secundario poco líquido |

La conversión usa el cambio diario del BCE, disponible desde 1999. El cierre de Nueva York es posterior al europeo, así que esas series van unas horas desfasadas.

### Correcciones aplicadas a los datos de Yahoo

| Empresa o contrato | Corrección |
|---|---|
| AXA, Inditex, Intesa, UniCredit | Dividendos falsos anulados |
| Deutsche Börse | Empieza el 01-06-2001; split 2:1 de 2007 aplicado |
| Unibail | Precios anteriores al 03-05-2013, que venían a la mitad |
| Vivendi | Anulados los saltos del 9 y el 16-12-2024 (escisión). Se pierde la rentabilidad real de esos dos días |
| KPN, yen (`6J_F`) | Descartado un día erróneo |
| ASML, Philips, Fresenius, Flutter, platino (`PL_F`) | Descartado el tramo inicial incoherente |

Saltos reales que se conservan: Volkswagen (2008), Fortis (2008), AIB (2009 y 2011), Ahold (2003) y argenx (2017).

### Miembros actuales (50)

| Empresa | Símbolo | En el índice |
|---|---|---|
| AB InBev | `ABI_BR` | 21-09-2009 a hoy |
| Adidas | `ADS_DE` | 19-09-2016 a hoy |
| Adyen | `ADYEN_AS` | 21-09-2020 a hoy |
| Ahold Delhaize | `AD_AS` | 01-01-2000 a 23-09-2007; 19-09-2016 a hoy |
| Air Liquide | `AI_PA` | 01-01-2000 a hoy |
| Airbus (antes EADS) | `AIR_PA` | 18-03-2013 a hoy |
| Allianz | `ALV_DE` | 01-01-2000 a hoy |
| argenx | `ARGX_BR` | 22-09-2025 a hoy |
| ASML | `ASML_AS` | 18-06-2012 a hoy |
| AXA | `CS_PA` | 01-01-2000 a hoy |
| Banco Santander | `SAN_MC` | 01-01-2000 a hoy |
| BASF | `BAS_DE` | 01-01-2000 a hoy |
| Bayer | `BAYN_DE` | 01-01-2000 a hoy |
| BBVA | `BBVA_MC` | 01-01-2000 a 20-09-2020; 20-09-2021 a hoy |
| BMW | `BMW_DE` | 20-09-2010 a hoy |
| BNP Paribas | `BNP_PA` | 01-01-2000 a hoy |
| Danone | `BN_PA` | 18-09-2000 a hoy |
| Deutsche Bank | `DBK_DE` | 01-01-2000 a 23-09-2018; 22-09-2025 a hoy |
| Deutsche Börse | `DB1_DE` | 15-10-2007 a 17-06-2012; 23-09-2019 a hoy |
| Deutsche Telekom | `DTE_DE` | 01-01-2000 a hoy |
| DHL Group | `DHL_DE` | 23-09-2013 a hoy |
| Enel | `ENEL_MI` | 20-03-2000 a hoy |
| Engie | `ENGI_PA` | 22-07-2008 a 19-09-2021; 21-09-2026 a hoy |
| Eni | `ENI_MI` | 01-01-2000 a hoy |
| EssilorLuxottica | `EL_PA` | 18-06-2012 a hoy |
| Ferrari | `RACE_MI` | 18-09-2023 a hoy |
| Hermès | `RMS_PA` | 20-12-2021 a hoy |
| Iberdrola | `IBE_MC` | 22-09-2003 a hoy |
| Inditex | `ITX_MC` | 19-09-2011 a hoy |
| Infineon | `IFX_DE` | 22-03-2021 a hoy |
| ING | `INGA_AS` | 01-01-2000 a hoy |
| Intesa Sanpaolo | `ISP_MI` | 02-01-2007 a hoy |
| L'Oréal | `OR_PA` | 01-01-2000 a hoy |
| LVMH | `MC_PA` | 01-01-2000 a hoy |
| Mercedes-Benz (antes Daimler) | `MBG_DE` | 01-01-2000 a hoy |
| Munich Re | `MUV2_DE` | 01-01-2000 a hoy |
| Nokia | `NOKIA_HE` | 01-01-2000 a 17-03-2013; 22-09-2014 a 21-03-2021; 19-09-2022 a 21-09-2025; 21-09-2026 a hoy |
| Nordea | `NDA_FI_HE` | 19-09-2022 a hoy |
| Prosus | `PRX_AS` | 21-09-2020 a hoy |
| Rheinmetall | `RHM_DE` | 23-06-2025 a hoy |
| Safran | `SAF_PA` | 21-09-2015 a hoy |
| Saint-Gobain | `SGO_PA` | 01-01-2000 a 19-03-2000; 24-09-2001 a 23-09-2018; 18-09-2023 a hoy |
| Sanofi | `SAN_PA` | 01-01-2000 a hoy |
| SAP | `SAP_DE` | 28-07-2004 a hoy |
| Schneider Electric | `SU_PA` | 24-09-2007 a hoy |
| Siemens | `SIE_DE` | 01-01-2000 a hoy |
| Siemens Energy | `ENR_DE` | 22-09-2025 a hoy |
| TotalEnergies | `TTE_PA` | 01-01-2000 a hoy |
| UniCredit | `UCG_MI` | 01-01-2000 a 18-09-2016; 27-02-2023 a hoy |
| Vinci | `DG_PA` | 24-09-2007 a hoy |

### Antiguos miembros con datos (38)

| Empresa | Símbolo | En el índice |
|---|---|---|
| Aegon | `AGN_AS` | 01-01-2000 a 19-09-2010 |
| Ageas (antes Fortis) | `AGS_BR` | 01-01-2000 a 20-09-2009 |
| AIB | `A5G_IR` | 30-06-2005 a 23-09-2007 |
| Alstom | `ALO_PA` | 22-09-2008 a 18-09-2011 |
| Amadeus | `AMS_MC` | 24-09-2018 a 19-09-2021 |
| ArcelorMittal | `MT_AS` | 24-09-2007 a 22-09-2013 |
| Carrefour | `CA_PA` | 01-01-2000 a 18-09-2016 |
| Ceconomy (antes Metro) | `CEC_DE` | 01-01-2000 a 17-09-2000 |
| CRH | `CRH` | 21-09-2009 a 21-09-2014; 19-09-2016 a 17-09-2023 |
| Crédit Agricole | `ACA_PA` | 20-09-2004 a 18-09-2011 |
| E.ON | `EOAN_DE` | 01-01-2000 a 23-09-2018 |
| Endesa | `ELE_MC` | 01-01-2000 a 09-10-2007 |
| Flutter | `FLUT` | 30-11-2020 a 17-12-2023 |
| Fresenius | `FRE_DE` | 21-09-2015 a 20-09-2020 |
| Generali | `G_MI` | 01-01-2000 a 18-09-2016 |
| Kering (antes PPR) | `KER_PA` | 01-01-2000 a 22-09-2002; 24-09-2018 a 22-06-2025 |
| Kone | `KNEBV_HE` | 21-09-2020 a 18-09-2022 |
| KPN | `KPN_AS` | 01-01-2000 a 23-09-2001 |
| Linde | `LIN` | 24-09-2018 a 26-02-2023 |
| Orange (antes France Télécom) | `ORA_PA` | 01-01-2000 a 20-09-2020 |
| Pernod Ricard | `RI_PA` | 21-09-2020 a 21-09-2025 |
| Philips | `PHIA_AS` | 01-01-2000 a 18-09-2022 |
| Renault | `RNO_PA` | 20-07-2005 a 20-09-2009 |
| Repsol | `REP_MC` | 01-01-2000 a 20-09-2015 |
| RWE | `RWE_DE` | 01-01-2000 a 20-09-2015 |
| Shell (por Royal Dutch) | `SHEL` | 01-01-2000 a 19-07-2005 |
| Société Générale | `GLE_PA` | 01-01-2000 a 20-09-2020 |
| Stellantis | `STLAM_MI` | 20-09-2021 a 21-09-2025 |
| Telecom Italia | `TIT_MI` | 01-01-2000 a 17-06-2012 |
| Telefónica | `TEF_MC` | 01-01-2000 a 20-09-2020 |
| Unibail-Rodamco-Westfield | `URW_PA` | 08-02-2010 a 22-09-2019 |
| Unilever | `UNA_AS` | 01-01-2000 a 29-11-2020 |
| Universal Music Group | `UMG_AS` | 21-09-2021 a 19-12-2021 |
| Vivendi | `VIV_PA` | 01-01-2000 a 20-09-2021 |
| Volkswagen ordinaria | `VOW_DE` | 11-12-2000 a 19-09-2004; 10-10-2007 a 07-02-2010 |
| Volkswagen preferente | `VOW3_DE` | 19-09-2011 a 20-09-2026 |
| Vonovia | `VNA_DE` | 21-09-2020 a 17-09-2023 |
| Wolters Kluwer | `WKL_AS` | 18-12-2023 a 20-09-2026 |

### Antiguos miembros sin datos (12)

Dejaron de cotizar y Yahoo no conserva sus precios. Harían falta LSEG, Bloomberg o Datastream.

| Empresa | En el índice |
|---|---|
| ABN Amro | 01-01-2000 a 14-10-2007 |
| Alcatel | 01-01-2000 a 21-09-2008 |
| Aventis | 01-01-2000 a 27-07-2004 |
| Canal+ (la antigua) | 14-02-2000 a 10-12-2000 |
| Dresdner Bank | 01-01-2000 a 22-07-2001 |
| Electrabel | 01-01-2000 a 17-09-2000 |
| HypoVereinsbank | 01-01-2000 a 21-09-2003 |
| Lafarge | 23-09-2002 a 23-09-2007 |
| Mannesmann | 01-01-2000 a 13-02-2000 |
| Sanpaolo IMI | 18-09-2000 a 01-01-2007 |
| Suez (la anterior a 2008) | 01-01-2000 a 21-07-2008 |
| TIM | 23-07-2001 a 29-06-2005 |

Las fechas de entrada de los miembros más antiguos son el 01-01-2000 porque ahí empieza el registro, no porque entraran ese día. Las fuentes de cada cambio están en `papers/README.md`.

## 6. EE. UU. (`us_data`)

Acciones estadounidenses desde el 31-12-1999, con precios de Yahoo. La referencia para los backtests es `^GSPC` (S&P 500), que está en el mismo dataset.

| Lista | Contenido | Limitación propia |
|---|---|---|
| `sp500` | Composición en cada fecha. Comprobada en `cryptows` el 25-12-2026: entre 499 y 505 miembros cada 30 de junio, de 2000 a 2026 | De 1.132 miembros históricos, 380 (33,6 %) no tenían datos en sept. 2026 |
| `nasdaq100` | Composición en cada fecha | Cobertura de datos sin medir |
| `sp500_liquid` | 292 empresas, en `work/estrategias/sp500_liquid.txt` | 266 figuran como miembros desde 1999 y sin fecha de salida: es una lista casi actual aplicada hacia atrás |
| `sp150_smoke`, `sp80_smoke` | Subconjuntos del S&P 500 | Solo comprueban que el proceso funciona. Las listas no están en el repo |
| `tech_giants_universe` | `AAPL`, `MSFT`, `META` | Elegidas a posteriori. La lista no está en el repo |
| `all` | Todo lo que tiene datos | Incluye microempresas poco líquidas |

**Restricciones:**

- **Sesgo de supervivencia sin resolver.** Las listas `sp500` y `nasdaq100` tienen la composición correcta, pero faltan los precios de muchas empresas desaparecidas. No es apto para backtests que dependan de bajas anteriores a 2018.
- **Una reconstrucción completa lo empeora:** Yahoo ya no sirve algunas empresas que el dataset anterior sí conservaba. En octubre de 2026 se perdieron unos 2.400 símbolos.
- **`sp500_liquid` no se instala sola:** hay que copiarla a la carpeta `instruments/` del dataset.
- **No hay `DJIA` ni `SP400`:** su recopilador no tiene fuente de datos.
- **Memoria:** `sp500` completo con Alpha158 no cabe bien en 7 GB. Para eso existen las listas `smoke`.
- **Última fecha:** en un backtest, termina unos días antes del final del calendario. Qlib necesita una sesión posterior.
- **Huecos tras lunes o festivos:** los hubo en noviembre de 2026. Ver `Instalacion_Entorno_Qlib.md`, apartado 10.

## 7. Criptomonedas (`crypto_data`)

Nueve monedas en dólares, en `~/.qlib/qlib_data/crypto_data`. El histórico viene de CryptoCompare y los días nuevos, de Coinbase. La primera vez hay que recuperar el histórico: ver 9.5.

| Símbolo | Moneda | Desde |
|---|---|---|
| `btc` | Bitcoin | 17-07-2010 |
| `ltc` | Litecoin | 29-09-2013 |
| `doge` | Dogecoin | 01-02-2014 |
| `xlm` | Stellar | 04-09-2014 |
| `xrp` | XRP | 29-01-2015 |
| `eth` | Ethereum | 07-08-2015 |
| `link` | Chainlink | 21-09-2017 |
| `ada` | Cardano | 01-10-2017 |
| `sol` | Solana | 10-04-2020 |

Subconjuntos usados en los experimentos (`work/crypto/experiment_protocol.json`):

| Nombre | Monedas |
|---|---|
| `original_5` | BTC, ETH, SOL, XLM, ADA |
| `full_9` | Las nueve |
| `reduced_8_no_xlm` | Las nueve menos XLM |

**Restricciones:**

- **Ninguno de los tres subconjuntos superó los criterios** fijados en el protocolo. El periodo de prueba final sigue reservado y no debe tocarse.
- **Sesgo de supervivencia:** son monedas elegidas hoy. No están las que fracasaron.
- **Muy pocas para comparar entre ellas:** 9 como máximo, y menos cuanto más atrás.
- **Cotizan todos los días**, fines de semana incluidos. No se pueden alinear sin más con acciones ni anualizar con 252 sesiones.
- **Varias fuentes:** histórico de CryptoCompare y días nuevos de Coinbase, ambos en dólares. La alternativa de Binance usa USDT.
- **El dataset se genera a partir de los CSV.** Las correcciones se hacen en ellos, nunca en `crypto_data`.
- **Los CSV no están en git.** El histórico hasta el 25-10-2026 se puede recuperar del historial de git (ver 9.5).
- **Los primeros años tienen precios erróneos** en origen, sin corregir: cierres a cero en XLM (2014 a febrero de 2016) y LTC (octubre de 2013), saltos imposibles en DOGE (2014 a marzo de 2016), BTC muy por debajo del mercado en febrero de 2014 y máximos disparatados en LINK (septiembre a noviembre de 2017). Empieza en 2018 o fíltralos.
- **La carpeta antigua `data/qlib` ya no se usa.**

### Dónde están los datos

| Qué | Dónde |
|---|---|
| CSV, uno por moneda | `scripts/crypto/csv_data/crypto_cryptocompare/ohlcv/`, en el repo |
| Dataset de Qlib | `~/.qlib/qlib_data/crypto_data` |

`crypto_data` no existe hasta que se ejecuta la conversión. Si `ls` dice `No such file or directory`, lánzala desde la raíz del repo:

```bash
conda activate qlib
python scripts/restore_crypto_history.py            # solo la primera vez
python scripts/build_extra_universes.py crypto      # crea o actualiza crypto_data
ls -l ~/.qlib/qlib_data/crypto_data                 # calendars, features, instruments
python work/crypto/verificar_datos_crypto.py        # comprueba las nueve monedas
```

### Cargarlos en Qlib

```python
import qlib
from qlib.constant import REG_US
from qlib.data import D

qlib.init(provider_uri="~/.qlib/qlib_data/crypto_data", region=REG_US, kernels=1)

# Las nueve monedas
df = D.features(
    D.instruments("crypto"),
    ["$open", "$high", "$low", "$close", "$volume"],
    start_time="2018-01-01",
)

# Una columna por moneda
cierres = df["$close"].unstack("instrument")

# Solo bitcoin, con la rentabilidad diaria y la media de 20 días
btc = D.features(
    ["btc"],
    ["$close", "$close/Ref($close, 1)-1", "Mean($close, 20)"],
    start_time="2018-01-01",
)
```

- **Símbolos en minúsculas:** bitcoin es `btc`, no `BTC-USD`.
- **Rentabilidad anual:** anualiza con 365 días.
- **Combinar con otros universos:** `qlib.init` abre una sola carpeta. Carga cada dataset en un proceso aparte, guarda los cierres y únelos por fecha con pandas.

## 8. Uso

```python
import qlib
from qlib.data import D

qlib.init(provider_uri="~/.qlib/qlib_data/eu_stock_data", region="us")

# Todas las empresas, en continuo
D.features(D.instruments("eurostoxx50_ever"), ["$close"], start_time="2000-01-01")

# Solo los miembros de cada fecha
D.features(D.instruments("eurostoxx50_pit"), ["$close"], start_time="2008-01-01")
```

Para otro universo, cambia `provider_uri` y la lista. Para criptomonedas hay un ejemplo completo en el apartado 7.

## 9. Cómo actualizar cada universo

Todos los comandos se lanzan desde la raíz del repo, con el entorno activado (`conda activate qlib`).

| Universo | Comando principal | Frecuencia recomendada |
|---|---|---|
| Futuros | `python scripts/build_extra_universes.py futures` | Diaria o semanal |
| ETFs | `python scripts/build_extra_universes.py etf` | Diaria o semanal |
| EURO STOXX 50: precios | `python scripts/build_extra_universes.py stocks` | Diaria o semanal |
| EURO STOXX 50: composición | A mano, en el script | Tras cada revisión |
| STOXX Europe 600 | `python scripts/build_stoxx600.py` | Mensual, ver 10 |
| EE. UU.: precios e índices | `./scripts/update_us_qlib_daily.sh` | Martes a viernes |
| EE. UU.: resincronización | `./scripts/update_us_qlib_rebuild.sh` | Sábados |
| `sp500_liquid` y listas propias | A mano | Cuando cambies el criterio |
| Criptomonedas: histórico | `python scripts/restore_crypto_history.py` | Una sola vez, ver 9.5 |
| Criptomonedas: días nuevos | `python scripts/build_extra_universes.py crypto` | Diaria |

### 9.1. Futuros, ETFs y EURO STOXX 50

```bash
python -u scripts/build_extra_universes.py all 2>&1 | tee scripts/logs/extra.log
python scripts/check_extra_universes.py 2>/dev/null       # opcional: revisa saltos
```

- `all` equivale a `futures etf stocks crypto`. También se pueden lanzar por separado.
- Futuros, ETFs y acciones descargan siempre el histórico completo. Las criptomonedas solo añaden los días nuevos (ver 9.5).
- Si falla un símbolo, se conserva su última copia. Si falla más del 20 %, no se toca el dataset.
- La versión anterior queda en una carpeta terminada en `.prev`.
- Mira en la salida las líneas `AVISO` y `REVISAR`. Las `CORREGIDO` son normales.

Para añadir o quitar futuros y ETFs, edita las tablas `FUTURES` y `ETFS` del script. Comprueba el símbolo con `python scripts/build_extra_universes.py check` antes de descargar.

### 9.2. Composición del EURO STOXX 50

STOXX la revisa cada septiembre, y a veces hay cambios en otras fechas. Cuando ocurra:

1. Añade una línea al final de `STOXX_CHANGES`, con la fecha efectiva, las que salen y las que entran:
   ```text
   2027-09-20|SALE1.PA,SALE2.DE|ENTRA1.MI,ENTRA2.AS
   ```
   Los símbolos son solo un ejemplo.
2. Apunta la fuente en `papers/README.md`.
3. Ejecuta `python scripts/build_extra_universes.py stocks`. Si el total deja de ser 50, el script se detiene y dice en qué fecha.

### 9.3. EE. UU.

```bash
./scripts/update_us_qlib_daily.sh                     # incremental: sesiones nuevas
US_ALL_UNIVERSE_MODE=known NORMALIZE_MAX_WORKERS=1 ./scripts/update_us_qlib_rebuild.sh
./scripts/update_us_qlib_rebuild.sh --full            # desde 1999: usar solo si es imprescindible
```

- **La segunda** reescribe desde el día 1 del mes anterior y corrige huecos recientes.
- **`--full`** tarda unas 19 horas y puede perder empresas desaparecidas. Haz antes una copia del dataset.
- Todas actualizan también `sp500` y `nasdaq100`.
- Los temporales van a `/opt/qlib_work`. Si no existe, define `QLIB_US_WORK_DIR` con otra carpeta.
- La programación con cron y las copias de seguridad están en `Instalacion_Entorno_Qlib.md`, apartados 7 a 9.

Para refrescar solo la composición de un índice, sin precios:

```bash
export PYTHONPATH="$(pwd)/scripts:$(pwd)"
python scripts/data_collector/us_index/collector.py --index_name SP500 \
  --qlib_dir ~/.qlib/qlib_data/us_data --method parse_instruments
```

Vale también con `NASDAQ100`.

### 9.4. Listas propias de EE. UU.

No se actualizan solas. Son ficheros de texto en `~/.qlib/qlib_data/us_data/instruments/`, con símbolo, fecha de inicio y fecha de fin separados por tabuladores.

```bash
cp work/estrategias/sp500_liquid.txt ~/.qlib/qlib_data/us_data/instruments/
```

Los precios sí se actualizan con el resto de `us_data`. Tras un `--full`, comprueba que las listas propias sigan ahí. Las listas `smoke` y `tech_giants_universe` solo existen en esa carpeta: guarda una copia en el repo si las quieres conservar.

### 9.5. Criptomonedas

**Paso 1. Recuperar el histórico (solo la primera vez en cada máquina).** No necesita clave ni conexión:

```bash
python scripts/restore_crypto_history.py
```

- Lee del historial de git (commit `6ddc4599`) las nueve monedas, desde su primer precio hasta el 25-10-2026, y escribe los CSV en `scripts/crypto/csv_data/crypto_cryptocompare/ohlcv/`.
- No toca los CSV que ya tengan histórico.
- `download_crypto_cryptocompare.py` bajaba esos mismos datos, pero necesita una clave de CryptoCompare, que ya no se puede usar.

**Paso 2. Crear o actualizar el dataset.** Es el único comando del día a día:

```bash
python scripts/build_extra_universes.py crypto
```

- Añade los días nuevos desde Coinbase y lo convierte a Qlib en `crypto_data`.
- Al final muestra desde y hasta cuándo llega cada moneda, y avisa si faltan días.
- **Si falta el histórico, se detiene** y no toca el dataset.

**Experimentos de `work/crypto`.** Leen de `crypto_data` sin configurar nada. Para usar otra carpeta, define `CRYPTO_QLIB_OUTPUT_DIR`.

- **No uses `dump_coingecko_to_qlib.py`:** escribe los ficheros con un formato incorrecto y estropearía el dataset. Por eso sigue apuntando a la carpeta antigua.
- `run_daily_pipeline.sh` actualiza los datos y además **genera la señal y ejecuta la cartera simulada**. No lo uses si solo quieres actualizar datos.

### 9.6. Automatizar futuros, ETFs, EURO STOXX 50 y criptomonedas

No están programados. Esta línea de cron actualiza los cuatro de martes a sábado a las 7:10, después de EE. UU.:

```cron
10 7 * * 2-6 cd /opt/src/qlib && mkdir -p scripts/logs && flock -w 36000 /tmp/qlib_us_cron.lock $HOME/anaconda3/envs/qlib/bin/python -u scripts/build_extra_universes.py all >> scripts/logs/cron_extra.log 2>&1
```

Las rutas son las de `cryptows`. En el WSL de Windows, el repo está en `/mnt/e/src/qlib` y el entorno en `~/miniconda3`, y cron solo funciona mientras WSL está abierto.

### Comprobar hasta qué fecha llegan los datos

```bash
for d in futures_data eu_etf_data eu_stock_data crypto_data eu600_data us_data; do
  echo "$d: $(tail -1 ~/.qlib/qlib_data/$d/calendars/day.txt)"
done
```

## 10. STOXX Europe 600 (`eu600_data`)

Lo construye `scripts/build_stoxx600.py`, en euros y desde el año 2000. La composición sale de las listas que publica STOXX (`scripts/stoxx600_members.py`), desde octubre de 2015, y los precios, de Yahoo.

```python
import qlib
from qlib.constant import REG_US
from qlib.data import D

qlib.init(provider_uri="~/.qlib/qlib_data/eu600_data", region=REG_US)
D.features(D.instruments("stoxx600_pit"), ["$close"], start_time="2020-01-01")
```

- **Entrenar:** `stoxx600_ever` o `stoxx600_pit`.
- **Backtest:** `stoxx600_pit` o `stoxx600_liquid`, con `benchmark="EXSA_DE"`: es el ETF del índice, con dividendos.

### Cobertura: miembros con precios, de 600, en la última lista de cada año

| 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 78 % | 80 % | 82 % | 85 % | 87 % | 89 % | 92 % | 93 % | 95 % | 97 % | 98 % | 99,8 % |

### Restricciones

- **Evalúa desde 2020.** Antes faltan demasiados miembros, y no al azar: son sobre todo empresas compradas (ARM, SABMiller) o quebradas (Carillion, Thomas Cook).
- **Altas y bajas con algo de retraso.** Cuentan desde el día laborable siguiente a la lista que las muestra. Las listas de marzo, junio, septiembre y diciembre no dicen quién es miembro, así que esos cambios llegan unas semanas tarde, pero nunca antes de conocerse.
- **Sin listas entre junio y septiembre de 2018.** Los cambios de esos meses entran el 2 de octubre.
- **Divisas.** Todo se pasa a euros con el cambio diario del BCE. El precio sin ajustar, `$close/$factor`, también está en euros.
- **Calendario.** Días en que abre al menos el 30 % de los valores. En los festivos de un solo país hay huecos.
- **Empresas descartadas.** De las que salieron del índice, solo se aceptan las encontradas por ISIN y unas pocas revisadas a mano (`ACCEPT` y `RELISTED`, en el script).
- **Saltos falsos corregidos:** Holcim, Hiab, Ørsted, Playtech y Vivendi (escisiones, ampliaciones y dividendos extraordinarios). Se anula el salto entero de ese día. Se han revisado los de más del 40 % mientras eran miembros; puede haber errores menores.
- **Atos** termina el 11-11-2024, antes de su ampliación masiva.
- **Consumo de memoria.** Con unas 800 empresas, empieza por `stoxx600_liquid` si vas justo.

### Actualizar

```bash
python scripts/build_stoxx600.py              # todo: listas, símbolos y precios
python scripts/build_stoxx600.py --only-data  # solo precios
python scripts/build_stoxx600.py --cached     # reconstruye con los precios ya bajados
```

- STOXX publica la lista a primeros de mes. Entre medias basta con `--only-data`.
- Necesita `pip install pdfplumber`. No entra en `build_extra_universes.py all`.
- Al final muestra la cobertura, los nombres dudosos y los saltos de más del 40 % sin explicar. Las correcciones se añaden en `b.FIXES`, dentro del script.
- Las listas de STOXX se guardan en `~/.qlib/extra_source/stoxx600`, fuera de git. Revisa sus condiciones de uso antes de redistribuirlas.
