# Nivel 3: ¿qué sale cuando no hay nada?

Pide a 1.000 personas que lancen una moneda diez veces. Una sacará diez caras. No tiene un don: **había 1.000 personas.** Si solo te presentan a esa, te parecerá magia.

Con las estrategias pasa lo mismo. Quien te enseña la buena casi nunca dice cuántas probó.

| Fichero | Qué es |
|---|---|
| `calibracion_nula.py` | Fabrica mercados sin señal y mide qué Sharpes salen por azar |
| `test_calibracion_nula.py` | Las pruebas |
| `histograma.png` | El resultado con tus datos |

## Cuatro palabras

**Hipótesis nula.** «Aquí no hay nada». Es lo que se supone hasta que los datos lo hagan difícil de creer.

**Distribución nula.** Todos los resultados que salen cuando no hay nada. Es la vara de medir.

**Valor p.** De cada 100 mercados sin señal, cuántos dan un resultado igual o mejor que el tuyo. Un p de 0,03 son 3 de cada 100. **No** es la probabilidad de que tu estrategia sea mala.

**Sharpe deflactado.** El Sharpe después de restarle lo que la suerte regala por haber probado muchas veces.

## Un ejemplo a mano

Una idea inútil parece buena el 5 % de las veces. Si pruebas varias, ¿qué probabilidad hay de que al menos una lo parezca?

Que ninguna engañe: 0,95 × 0,95 × 0,95... Lo contrario es 1 − 0,95ᵏ.

| Ideas probadas | Probabilidad de un falso hallazgo |
|---:|---:|
| 1 | 5 % |
| 5 | 23 % |
| 20 | 64 % |
| 60 | 95 % |

Con 60 ideas inútiles, lo raro es **no** encontrar nada.

## Cómo se fabrica un mercado sin señal

1. **Se cogen los datos reales**, para conservar sus sustos y sus colas.
2. **Se iguala la ganancia media** de todas las acciones.
3. **Se cortan en trozos de 21 días** y se vuelven a pegar en un orden al azar, el mismo para todas.

### Una corrección al plan

El plan dice que basta con barajar bloques. **No basta: falta el paso 2.** Una acción que subió mucho sigue siendo la que más sube después de barajar, así que elegir ganadoras funciona en un mercado que debería ser puro azar. Con tus datos, barajar sin igualar da un Sharpe medio de **0,73** a comprar lo que más subió en 250 días. La vara estaría torcida.

## El experimento con tus datos

Veinte ideas razonables: comprar las 30 acciones que más han subido, o las más volátiles, a distintos plazos, y también sus contrarias. Se usan 530 acciones, 2.257 días y 200 mercados sin señal. El Sharpe mide la ventaja sobre tener todas a partes iguales, sin costes.

![Histograma](histograma.png)

| | Sharpe |
|---|---:|
| Una idea inútil: supera esto 5 de cada 100 veces | 0,61 |
| La **mejor** de 20 ideas inútiles, valor típico | 0,59 |
| La mejor de 20 inútiles: supera esto 5 de cada 100 veces | 1,03 |
| **La mejor con tus datos** (las más volátiles del último año) | **0,89** |

- **Si fuera la única idea probada:** p = 0,01. Parece un hallazgo.
- **Contando las 20:** p = 0,12, y el Sharpe deflactado es 0,72 cuando se pide 0,95.

**Tres conclusiones**

1. **Buscar entre 20 ideas regala un Sharpe de 0,6.** Es el punto de partida, no un logro.
2. **El mismo resultado pasa de «hallazgo» a «no demostrado» al contar los intentos.** Por eso hay que apuntarlos.
3. **Hay además una señal de alarma en los datos.** De las 20 ideas, 16 ganan, y a menudo ganan una y su contraria. La causa más probable es la del Nivel 0: solo hay acciones con historia completa hasta hoy, y entre las volátiles faltan las que se hundieron. Este contraste mide la suerte, **no arregla unos datos sesgados.**

## Las pruebas

| Prueba | Respuesta conocida |
|---|---|
| Contraste con datos al azar | Rechaza alrededor del 5 % de las veces |
| Señal puesta a propósito | La encuentra |
| Quedarse con la mejor de 20 ideas inútiles | Engaña el 64 %; con el Sharpe deflactado, menos del 8 % |
| Barajar sin igualar medias | Deja señal; igualando, desaparece |
| Contra el motor del Nivel 1 | La misma cuenta |

## Lo que este nivel no resuelve

- **Los intentos que no apuntaste.** Cambiar una fecha porque «quedaba mejor» también es un intento.
- **Ideas que se parecen.** Momentum a 120 y a 250 días no son dos intentos independientes. Comparar con la mejor de cada mercado ya lo tiene en cuenta; la fórmula 1 − 0,95ᵏ, no.

## Cómo usarlo

```bash
cd work/formacion/nivel3
python calibracion_nula.py --sintetico --mercados 50     # sin datos, unos segundos
python calibracion_nula.py --grafico histograma.png      # con us_data, unos 3 minutos
```
