# Nivel 2: ¿es real o es suerte?

Lanzas una moneda 10 veces y salen 6 caras. ¿Está trucada? No lo sabes: con 10 lanzamientos, 6 caras es normal. Con 1.000 lanzamientos y 600 caras, sí lo sabrías. **El resultado es el mismo, un 60 %. Lo que cambia es cuánta información hay detrás.**

Este nivel hace esa cuenta con estrategias.

| Fichero | Qué es |
|---|---|
| `estadistica.py` | `evaluar_senal`: si una señal predice algo. `comparar`: si una estrategia gana a otra |
| `test_estadistica.py` | Las pruebas, con miles de mercados inventados |

## Cuatro palabras

**IC.** Cada día ordenas las acciones por tu señal, y luego por lo que ganaron. El IC mide cuánto se parecen los dos órdenes: 0 es azar y 1 es acertarlo todo. En bolsa, un 0,05 sostenido ya sería bueno.

**Error estándar.** Cuánto cambiaría tu media si pudieras repetir la historia. Baja cuando tienes más datos **independientes**: con cuatro veces más datos, la mitad de error.

**Intervalo del 95 %.** Un rango calculado con un método que acierta 95 de cada 100 veces. Si incluye el cero, no puedes descartar que sea suerte.

**t.** La media dividida por su error. Como regla rápida, por debajo de 2 no hay nada demostrado.

## Un ejemplo a mano

Cinco periodos independientes, con un IC de 0,02, 0,06, −0,01, 0,05 y 0,03.

1. Media: 0,03.
2. Dispersión entre ellos: 0,0274.
3. Error estándar: 0,0274 / √5 = 0,0122.
4. t = 0,03 / 0,0122 = 2,45.
5. Con solo 5 datos, el margen no es 2 errores, sino 2,78. Intervalo: 0,03 ± 0,034, de **−0,004 a 0,064**.

Cuatro de cinco periodos salieron positivos y aun así **no basta**: el cero está dentro.

## La trampa: contar mal los datos

Inventé 800 mercados con una señal que **no predice nada**. Cada uno tiene 40 acciones y 779 fechas útiles, y mide la rentabilidad a 20 días. Un método honesto debería «descubrir» algo por error solo el 5 % de las veces.

| Qué cuentas como un dato | Datos que crees tener | Falsos descubrimientos |
|---|---:|---:|
| Cada fila (acción y día) | 31.160 | **79 %** |
| Cada fecha | 779 | **65 %** |
| Bloques de fechas (nuestro método) | unos 50 | **6 %** |

- **Las filas engañan** porque las acciones de un sector suben y bajan juntas. No son opiniones independientes.
- **Las fechas engañan** porque la rentabilidad a 20 días de hoy y la de mañana comparten 19 días. Es casi el mismo dato contado dos veces.

El método parte el tiempo en bloques de cuatro horizontes, hace la media de cada bloque y mira cuánto varían esas medias. No es perfecto: el 6 % está algo por encima del 5 %.

## Dos casos tuyos

**El adivino del Nivel 1: 19 % contra 13 %.** `comparar` da una ventaja media de 7,8 puntos al año, con un intervalo de **−5,8 a +21,4**. El cero está dentro, así que no demuestra nada. Eran 2.000 días, casi 8 años.

**El momentum a 120 días que ya auditaste.** Tenías un IC de 0,032, una t cercana a 0,9 y unas 17 observaciones independientes. De ahí sale:

- Un intervalo de **−0,04 a 0,11**.
- Con esos datos solo podías detectar un IC de 0,11 o más.
- Para detectar uno de 0,032 harían falta unos 165 periodos de 120 días: **casi 80 años**.

No significa que el momentum no funcione. Significa que **ese experimento no podía contestar**, y eso se podía saber antes de hacerlo. Son cuentas aproximadas, a partir de las cifras de tu auditoría.

## La pregunta que va antes de medir

`fechas_necesarias` dice cuántos datos hacen falta. Con una dispersión del IC de 0,20 entre periodos, y para acertar 8 de cada 10 veces:

| IC real | Rentabilidad a 1 día | A 20 días | A 120 días |
|---|---:|---:|---:|
| 0,02 | 3 años | 62 años | 374 años |
| 0,05 | 6 meses | 10 años | 60 años |
| 0,10 | 1 mes y medio | 2,5 años | 15 años |

Los horizontes cortos dan más datos, pero también más rotación y más costes, como viste en el Nivel 1. Ese equilibrio no tiene atajo.

## Las pruebas

| Prueba | Respuesta conocida |
|---|---|
| 1.000 mercados con un IC real de 0,05 | La media sale 0,05 y el intervalo acierta alrededor del 95 % |
| Señal inútil con rentabilidades solapadas | El método ingenuo se equivoca más del 40 % de las veces; el nuestro, menos del 10 % |
| Potencia | Con las fechas que pide la fórmula, detecta el efecto 8 de cada 10 veces |
| Sin solapamiento | Da lo mismo que la prueba t clásica |

## Lo que este nivel no resuelve

- **Probar muchas ideas.** Si pruebas 20 señales inútiles, lo normal es que una salga «significativa». Es el Nivel 3.
- **Datos incompletos.** La estadística no arregla las empresas que faltan (Nivel 0).
- **Que el futuro se parezca al pasado.** Un intervalo describe el periodo medido.

## Cómo usarlo

```python
from estadistica import medir_media, fechas_necesarias

print(medir_media([0.02, 0.06, -0.01, 0.05, 0.03]))   # el ejemplo a mano
print(fechas_necesarias(efecto=0.05, dispersion=0.20))  # 126
```
