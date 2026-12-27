# Nivel 4: ¿de dónde sale lo que gano?

Si la bolsa sube un 20 % y tu cartera un 22 %, ¿eres bueno? Depende. Si tu cartera se mueve un 10 % más que la bolsa, ese 22 % es lo que tocaba.

**Beta** es estar en el mercado: se compra con un ETF barato. **Alfa** es lo que queda después de descontarlo. Es lo único por lo que merece la pena trabajar.

| Fichero | Qué es |
|---|---|
| `atribucion.py` | `atribuir`: reparte la rentabilidad entre factores y alfa |
| `test_atribucion.py` | Las pruebas |

## Un ejemplo a mano

En un año, el efectivo da un 2 % y la bolsa un 12 %. Tu cartera tiene beta 1,2 y gana un 15 %.

1. La bolsa ha dado 12 − 2 = **10 puntos** más que el efectivo.
2. Por tu beta te tocaban 1,2 × 10 = **12 puntos**.
3. Tú has sacado 15 − 2 = **13 puntos**.
4. Alfa = 13 − 12 = **1 punto**.

Has ganado 3 puntos más que la bolsa, pero 2 son por arriesgar más. Y falta saber si el punto que queda es suerte (Nivel 2).

## Los tres factores que uso

| Factor | Qué mide | Cómo se aproxima |
|---|---|---|
| Mercado | La bolsa por encima del efectivo | SPY − BIL |
| Tamaño | Empresas pequeñas frente a grandes | IWM − SPY |
| Momentum | Las que venían subiendo | MTUM − SPY |

Son aproximaciones con ETFs. Los factores académicos se construyen acción a acción.

## Tus datos: cinco carteras, 2018-2026

Rentabilidad media anual por encima del efectivo, con los tres factores:

| Cartera | Total | Mercado | Tamaño | Alfa | ¿Demostrado? (t) |
|---|---:|---:|---:|---:|---|
| RSP: S&P 500 a partes iguales | 9,6 % | 11,2 % | −1,4 % | −0,2 % | No (−0,1) |
| QQQ: Nasdaq 100 | 17,3 % | 14,2 % | 0,7 % | 2,5 % | No (1,0) |
| `^GSPC`, sin dividendos | 10,6 % | 12,2 % | 0,0 % | **−1,5 %** | «Sí» (−10,8) |
| Miembros de cada día del S&P 500 | 11,0 % | 11,5 % | −1,5 % | 1,0 % | No (0,6) |
| Miembros **de hoy** hacia atrás | 15,1 % | 11,6 % | −1,5 % | **5,0 %** | «Sí» (3,4) |

El momentum no aparece porque aportó casi cero a todas.

**Lo que enseña cada fila**

- **RSP no tiene un defecto oculto.** Ganó menos que el índice porque lleva empresas más pequeñas, y las pequeñas lo hicieron peor. Descontado eso, el alfa es casi cero.
- **QQQ ganó mucho, y aun así no demuestra habilidad.** La mayor parte es mercado con beta 1,17. El alfa va de −2,5 % a +7,4 %.
- **Los dos únicos alfas «demostrados» son errores de datos.** El de `^GSPC` son los dividendos que faltan. El de los miembros de hoy es el sesgo de supervivencia del Nivel 0.

> **Un alfa estadísticamente significativo no significa que sea real.** La estadística descarta la suerte, no los errores. Ante un alfa grande y firme, primero revisa los datos.

## Las pruebas

| Prueba | Respuesta conocida |
|---|---|
| El propio mercado | Beta 1, alfa 0, R² 1 |
| El mercado por dos | Beta 2, alfa 0 |
| 30 acciones al azar | Beta alrededor de 1, alfa alrededor de 0 |
| Carteras sin alfa | Lo «descubre» alrededor del 5 % de las veces |
| Olvidar un factor | Fabrica un alfa falso; al incluirlo, desaparece |
| Olvidar el efectivo | Mitad bolsa y mitad efectivo al 4 % parece tener un 2 % de alfa |

Las dos últimas son las trampas más comunes al presumir de alfa.

## Lo que este nivel no resuelve

- **Los factores que no has puesto.** Alfa es «lo que no sé explicar», no «lo que hago bien».
- **Que la beta cambie.** Se calcula una sola para todo el periodo.
- **Los costes**, si la rentabilidad que le das no los descuenta.

## Cómo usarlo

```bash
cd work/formacion/nivel4
python atribucion.py      # la tabla de arriba, con us_data
```
