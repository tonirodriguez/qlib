# Nivel 5: validar sin mirar al futuro

Para saber si un alumno ha aprendido, no le pones en el examen los ejercicios que ya tenía resueltos. Con un modelo es igual: se entrena con unos datos y se examina con otros. **La dificultad en bolsa es que las respuestas del examen se cuelan sin que te des cuenta.**

| Fichero | Qué es |
|---|---|
| `purged_cv.py` | Las particiones correctas, las incorrectas y `revisar`, que las distingue |
| `test_purged_cv.py` | Las pruebas |

## Cómo se cuela el futuro

Tienes una señal el **lunes 1** y mides lo que gana la acción en los 20 días siguientes. Ese dato no «ocurre» el lunes: ocupa todo ese mes.

El dato del **martes 2** ocupa casi los mismos días. Si el lunes está en el entrenamiento y el martes en el examen, **el modelo ya ha visto 19 de los 20 días** que se le preguntan.

## Un ejemplo a mano

Datos del día 1 al 100, rentabilidad a 10 días y un día de retraso para comprar. El examen son los días 41 a 60.

- El dato del día **t** ocupa de **t** a **t + 11**.
- **Antes del examen** sirven los que terminan antes del 41: t + 11 < 41, así que **del 1 al 29**. Los días 30 a 40 se tiran. Eso es la **purga**.
- **Después del examen**, el último dato, el del 60, llega hasta el 71. Sirven **del 72 en adelante**.
- Con un **embargo** de 5 días se empieza en el 77. Es un margen extra, porque las señales cambian despacio.

Se pierden 27 de los 80 días posibles. Es el precio de un examen honesto.

## El experimento: una señal inútil, cuatro validaciones

Mercados inventados donde la señal **no predice nada**. El IC correcto es cero.

| Cómo se valida | IC que «descubre» | Datos contaminados |
|---|---:|---:|
| k-fold al azar, el de los manuales | **0,322** | 100 % |
| Trozos seguidos, sin purga | 0,007 | 4 % |
| Purgada con embargo | 0,000 | 0 % |
| Avance temporal | −0,005 | 0 % |

Son medias de 20 mercados, con un error de unos 0,005. Un IC de 0,32 sería el mejor de la historia, y aquí no hay absolutamente nada.

**El salto grande es dejar de barajar.** Usar trozos seguidos ya elimina casi todo el engaño en este ejemplo; la purga quita lo que queda en los bordes, que crece con el horizonte y con el número de trozos.

## Dos formas correctas

| | Purgada con embargo | Avance temporal |
|---|---|---|
| Entrena con | Pasado y futuro, sin solapes | Solo el pasado |
| Ventaja | Aprovecha todos los datos | Imita lo que harías de verdad |
| Pega | Usa datos posteriores al examen | Al principio entrena con poco |
| Úsala para | Comparar modelos | La comprobación final |

## Purgar filas no es purgar

Si tienes 500 acciones por día, quitar «20 filas» alrededor del examen quita **menos de un día**. Hay que contar en fechas. Es un fallo fácil de pasar por alto, porque el código parece purgar.

`revisar` lo detecta en cualquier partición, aunque la haya hecho otro programa:

```python
from purged_cv import revisar
revisar(fechas, particiones, horizonte=20)
# {'contaminados_%': 0.0, 'entrena_con_futuro': True, 'purga': True}
```

`fechas` es la fecha de cada fila, y `particiones`, una lista de parejas (filas de entrenamiento, filas de examen).

## Lo que este nivel no resuelve

- **Mirar el examen muchas veces.** Si pruebas 50 modelos con la misma validación, vuelves al Nivel 3.
- **Señales que ya llevan el futuro dentro**, como normalizar con la media de todo el periodo. Eso se arregla al calcularlas, no al validar.

## Cómo usarlo

```bash
cd work/formacion/nivel5
python purged_cv.py      # el experimento de la tabla
```
