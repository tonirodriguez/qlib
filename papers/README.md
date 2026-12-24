# Fuentes del histórico del EURO STOXX 50

| Fichero | Qué aporta |
|---|---|
| `SSE_2010_Index_Effect_OMXS30_vs_EUROSTOXX50.pdf` | Altas y bajas de 1998 a 2009 (tablas XII y XIII). Fuente principal de 2000-2009 |
| `IESE_2005_DI-0583-E_Eurostoxx50_1997-2004.pdf` | Altas y bajas de 1997 a 2004 (tabla 8) y las 50 empresas en diciembre de 2004 (tabla 4). Contraste |
| `LUT_2021_Vainikka_Index_Effects_DAX_EUROSTOXX50_FTSE100.pdf` | Efecto en precio y volumen de los cambios de índice. No detalla qué empresas entran y salen |

Con las dos primeras se construyó la tabla `PERIODS` de `build_extra_universes.py`.
Quedan sin documentar los cambios del 2010-01-01 al 2025-09-21.

## Origen

- SSE: https://arc.hhs.se/download.aspx?MediumId=1044
- IESE: https://www.iese.edu/media/research/pdfs/DI-0583-E.pdf
- LUT: https://lutpub.lut.fi/handle/10024/162543
