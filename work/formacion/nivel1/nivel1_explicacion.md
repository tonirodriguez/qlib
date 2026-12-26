# Nivel 1: el motor de backtest, explicado

Un motor de backtest contesta a una pregunta: **si hubiera tenido estas carteras en estas fechas, ¿cuánto habría ganado después de costes?** No decide qué comprar. Eso se lo das tú.

| Fichero | Qué es |
|---|---|
| `motor_bt.py` | El motor, sin qlib |
| `motor_bt_acciones.py` | Otra versión, escrita de otra forma, para vigilar a la primera |
| `test_motor_bt.py` | Las pruebas |

**Le das** los precios (una fila por día, una columna por activo), los pesos que quieres en cada fecha y el coste. **Te devuelve** la rentabilidad de cada día ya sin costes.

## Un ejemplo a mano

1.000 €, mitad en A y mitad en B, con un coste de 10 puntos básicos (0,10 %). Decides el lunes y vuelves a equilibrar con lo que ves el miércoles.

| Día | Precio A | Precio B | Qué pasa | Cartera |
|---|---:|---:|---|---:|
| Lunes | 10 | 10 | Decides 50/50. Aún no compras | 1.000,00 € |
| Martes | 10 | 10 | Compras 1.000 € y pagas el 0,10 %: 1 € | 999,00 € |
| Miércoles | 12 | 10 | A sube un 20 % y pesa la mitad: +10 %. Decides volver a 50/50 | 1.098,90 € |
| Jueves | 12 | 10 | A pesaba ya un 54,5 %. Vendes 50 € de A y compras 50 € de B: 0,10 € de coste | 1.098,80 € |
| Viernes | 12 | 11 | B sube un 10 % y pesa la mitad: +5 % | 1.153,74 € |

Cada día el motor hace lo mismo, y en este orden:

1. **El mercado mueve lo que ya tenías desde ayer.**
2. **Da de baja** lo que lleva demasiado tiempo sin cotizar.
3. **Al cierre, ejecuta** lo que decidiste ayer y cobra el coste.

El orden es lo importante. Si el paso 3 fuera antes que el 1, ganarías con acciones que todavía no tenías.

## Las decisiones que esconde cualquier backtest

**¿Cuándo se compra?** Un día después de decidir. Para saber el cierre del lunes hay que esperar a que cierre el lunes, y entonces ya no puedes comprar a ese precio.

**¿Qué pasa entre un rebalanceo y otro?** Nada: lo que sube pesa más. Por eso A pasa del 50 % al 54,5 %.

**¿Qué es la rotación?** Qué parte de la cartera cambias. Vender 50 € de A para comprar 50 € de B, con 1.100 €, es una rotación del 4,5 %. El coste se paga sobre las dos operaciones, el 9 %.

**¿Y si falta un precio?** La posición vale el último conocido y no se puede operar. Nunca se usa el precio siguiente (la tercera pregunta del Nivel 0).

**¿Y si una empresa desaparece?** Tras 10 sesiones sin precio, se vende al último conocido. No se vende el último día con datos porque ese día nadie sabía que era el último. En una quiebra es optimista; `perdida_baja=1` supone que se pierde todo.

## Las pruebas: respuestas que ya conocemos

| Prueba | Respuesta conocida |
|---|---|
| 1. Un solo activo, sin costes | Lo mismo que el activo |
| 2. Pesos constantes, sin costes | La fórmula del rebalanceo periódico |
| 3. Rotación | La suma hecha a mano |
| 4. Truncamiento | Cortar los datos en una fecha no cambia nada de lo anterior |
| 5. El adivino | Sin ver el futuro, no tiene ventaja |
| 6. Dos versiones | Pesos y acciones dan la misma cuenta, con costes, huecos y bajas |

También he metido cuatro errores a propósito en copias del motor: rellenar huecos hacia atrás, no dejar que los pesos se muevan, cobrar la mitad del coste y ejecutar un día antes. **Las pruebas detectan los cuatro.** El primero se le escapaba al truncamiento hasta que puse cortes en mitad de un hueco: una prueba solo ve lo que le pones delante.

### Una corrección al plan

El plan dice que el truncamiento es la prueba que detecta el look-ahead. **Detecta un tipo, pero no el más común.** Inventé un mercado al azar y un «adivino» que compra cada día la acción que más ha subido ese mismo día:

| Motor | Coste | Rentabilidad anual |
|---|---:|---:|
| Tramposo: pesos de hoy × rentabilidad de hoy | 0 | **13.276 %** |
| El nuestro, con un día de retraso | 0 | 19 % |
| El nuestro, con un día de retraso | 0,10 % | **−22 %** |
| Tener todo a partes iguales | 0 | 13 % |

El motor tramposo **supera el truncamiento**: cortar los datos no cambia su pasado, porque la trampa está dentro del mismo día. Por eso añadí la prueba 5.

La diferencia entre el 19 % y el 13 % es suerte: los precios son aleatorios. Saber cuándo una diferencia es suerte es el Nivel 2.

La tercera fila enseña otra cosa: cambiar toda la cartera casi cada día cuesta un 43 % al año, aunque cada operación cueste solo un 0,10 %.

## Lo que este motor no hace

- Mover el precio al comprar mucho. Con miles de euros da igual; con millones, no.
- Ventas en corto ni deuda: rechaza esos pesos.
- Comisión mínima por operación, impuestos ni intereses del efectivo. Con carteras pequeñas, la comisión mínima puede pesar bastante.
- Arreglar los datos: si faltan empresas (Nivel 0), el resultado sigue inflado.

## Cómo usarlo

```bash
cd work/formacion/nivel1
python -m pytest test_motor_bt.py
```

```python
import pandas as pd
from motor_bt import backtest, resumen

fechas = pd.bdate_range("2026-01-05", periods=5)
precios = pd.DataFrame({"A": [10, 10, 12, 12, 12], "B": [10, 10, 10, 10, 11]}, fechas)
pesos = pd.DataFrame({"A": [0.5, 0.5], "B": [0.5, 0.5]}, [fechas[0], fechas[2]])
r = backtest(precios, pesos, coste_bps=10)
print((1 + r.retornos).cumprod() * 1000)   # la tabla del ejemplo
# resumen(r) da rentabilidad anual, volatilidad, peor caída y costes: úsala con periodos largos
```
