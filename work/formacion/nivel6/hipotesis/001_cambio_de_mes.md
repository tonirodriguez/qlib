# Hipótesis 001: la bolsa sube más en el cambio de mes

| | |
|---|---|
| **Fecha del prerregistro** | 2026-12-27 |
| **Commit del prerregistro** | `56e95db90bfd73de937fb75831b189ce6995cbb8` (01:03:47) |
| **Estado** | cerrada: abandono |

## Antes de ejecutar

**Predicción:** desde 2006, el S&P 500 sube más, por día, en los cuatro días del cambio de mes (el último de un mes y los tres primeros del siguiente) que en los demás.

**Por qué debería funcionar:** no está claro. Se ha propuesto que a fin de mes entra dinero de nóminas y planes de pensiones, pero [McConnell y Xu (2008)](https://ideas.repec.org/a/taf/ufajxx/v64y2008i2p49-64.html) no encontraron pruebas de ello. Es un punto débil.

**Qué se ha visto ya:** ese artículo. Con datos de Estados Unidos de 1926 a 2005 da una media del 0,15 % diario en esos cuatro días y de casi cero en el resto. **Por eso se empieza en 2006: son datos que sus autores no pudieron ver.** No hemos calculado esto antes con nuestros datos.

**Datos:** `SPY` de `us_data`, `$close` (con dividendos), del 2006-01-01 al último mes completo. Es un solo ETF que ha existido todo el periodo, así que no hay sesgo de supervivencia.

**Test:** una observación por cada cambio de mes: media diaria de sus cuatro días menos media diaria de los días restantes hasta el siguiente cambio. Media de todas, con el intervalo del 95 % del Nivel 2 (`medir_media`).

**Hipótesis nula:** la diferencia es cero; esos días son como los demás.

**¿Puede contestar?** Sí. Con una volatilidad diaria del 1,2 % (supuesto) y unos 250 cambios de mes, el error sería de 0,042 puntos y se detectaría una diferencia de 0,12. La publicada es de 0,15.

**Criterio de éxito:** las dos cosas a la vez.
1. El intervalo del 95 % queda entero por encima de cero.
2. Estar en bolsa solo esos cuatro días, pagando 5 puntos básicos por operación, da mejor Sharpe que tener SPY siempre. Se calcula con el motor del Nivel 1 y el efectivo al 0 %.

**Criterio de abandono:** la diferencia media es cero o negativa, o el intervalo queda entero por debajo de 0,15 (el efecto publicado).

**Si queda en medio:** «no concluyente». Se cierra igual. No se prueban otras ventanas, otros índices ni otros años.

**Número de variantes:** 1.

---

## Resultado

**Fecha de ejecución y commit:** 2026-12-27, unos segundos después del commit del prerregistro. Una sola vez. Cifras completas en `001_resultado.json`.

**Cifras**

| | |
|---|---:|
| Periodo | 2006-01-03 a 2026-12-24 |
| Cambios de mes | 250 |
| Diferencia media por día | 0,011 puntos |
| Intervalo del 95 % | de −0,060 a 0,081 |
| t y valor p | 0,30 y 0,77 |
| Efecto detectable de verdad | 0,10 puntos |
| Sharpe solo en el cambio de mes, con costes | 0,16 |
| Sharpe siempre invertido | 0,56 |

**Veredicto, según el criterio escrito:** **abandono.** El intervalo queda entero por debajo de 0,15, el efecto publicado. Tampoco se cumple ninguna de las dos condiciones de éxito.

**Desviaciones del plan:** una. El plan decía «hasta el último mes completo». La diferencia media lo cumple, pero los dos Sharpes se calcularon hasta el 24 de diciembre de 2026, con el mes a medias. No afecta al veredicto, que depende solo de la diferencia media.

**Lo que no se puede concluir:**
- Que el efecto no existiera antes de 2006.
- Que sea exactamente cero: caben diferencias de hasta 0,08 puntos por día.
- Por qué no aparece. Puede haberse agotado al publicarse o no haber sido real; estos datos no lo distinguen.
