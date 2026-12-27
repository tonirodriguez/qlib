# Nivel 2, los conceptos: por qué la suerte engaña y cómo se mide

Léelo **antes** que `nivel2_explicacion.md`.

## 1. Lo que ves y lo que hay

**Qué es.** Una estrategia tiene una ventaja verdadera, que nadie conoce. Lo que mides es esa ventaja **más el azar** del periodo que te tocó.

**Por qué no se pueden separar a simple vista.** La historia ocurrió una sola vez. Si pudieras repetir 2018-2026 mil veces, con otras noticias y otros sustos, verías mil resultados distintos de la misma estrategia. Tú tienes uno.

Toda la estadística de este nivel contesta a una pregunta: **¿cuánto podría haber cambiado mi resultado solo por azar?**

## 2. El error estándar y la raíz de n

**Qué es.** Lo que suele variar una media de una repetición a otra.

**Por qué baja con más datos.** Los golpes de suerte van en las dos direcciones, y al promediar se cancelan entre sí.

**Por qué baja tan despacio.** No se cancelan del todo. Con una moneda perfecta, el porcentaje de caras se separa del 50 %:

| Lanzamientos | Error |
|---:|---:|
| 25 | 10 puntos |
| 100 | 5 puntos |
| 400 | 2,5 puntos |
| 2.500 | 1 punto |

Para la mitad de error hacen falta **cuatro veces más** datos. Es el paseo a cara o cruz del Nivel 1: la suma del azar crece con √n, y al dividir por n queda 1/√n.

**La consecuencia:** pasar de 8 a 10 años de datos casi no ayuda. Harían falta 32 para reducir el error a la mitad.

## 3. Datos independientes

**Qué es.** Un dato es independiente si no podías adivinarlo a partir de los otros.

**Por qué es lo que cuenta.** El azar solo se cancela si los golpes de suerte son **distintos**. Preguntar cien veces a la misma persona no es una encuesta de cien.

Hay dos formas de repetir sin darse cuenta: entre acciones y en el tiempo.

## 4. Las acciones se mueven juntas

**Por qué ocurre.** Comparten causas: los tipos de interés, el petróleo, el miedo. Un día de pánico caen casi todas.

**Con números.** Si la correlación entre acciones es de 0,30, así de poca información nueva dan para medir su media:

| Acciones | Equivalen a |
|---:|---:|
| 40 | 3,1 independientes |
| 500 | 3,3 independientes |

Pasar de 40 a 500 no aporta casi nada, porque lo que comparten no se cancela nunca. El límite es 1 / 0,30.

El IC compara unas acciones con otras dentro del mismo día, y eso quita el movimiento común. Aun así queda el de los sectores.

## 5. Las rentabilidades se solapan

**Por qué ocurre.** Lo que gana una acción del día 1 al 20 y lo que gana del 2 al 21 comparten 19 días. No son dos resultados: es casi el mismo, con una correlación de 0,95.

**Por qué engaña tanto.** El programa ve 779 fechas y cree tener 779 opiniones. Tiene unas 40 o 50. Calcula un error demasiado pequeño y cualquier ruido le parece un hallazgo: en el experimento del nivel, un 65 % de falsos descubrimientos en vez de un 5 %.

**Por qué lo arreglan los bloques.** Dentro de un bloque largo, los datos se repiten mucho; entre bloques, casi nada. Si haces la media de cada bloque y comparas **bloques**, ya cuentas cosas casi independientes.

## 6. El intervalo de confianza

**Qué es.** El resultado más y menos un margen: los valores verdaderos que encajan bien con lo que has visto.

**Por qué el margen es de unos dos errores.** Una media de muchos golpes de suerte pequeños se reparte en forma de campana, y en una campana el 95 % queda a menos de 1,96 errores del centro.

**Por qué con pocos datos es mayor.** Con cinco datos tampoco sabes bien cuánto varían: esa dispersión también es una estimación. La duda extra ensancha el margen a 2,78 errores. Con 30 datos ya es 2,05.

**Lo que no significa.** No es «hay un 95 % de probabilidad de que el valor esté aquí». El 95 % habla del método: de cada 100 intervalos calculados así, unos 95 aciertan. No sabes si el tuyo es de los otros cinco.

## 7. La t y el valor p

**Qué son.** La **t** cuenta a cuántos errores de cero está tu media. El **valor p** la traduce: si no hubiera nada, ¿cada cuánto saldría algo tan alejado de cero o más?

**Por qué se mira la t y no la media.** Ganar 4 puntos con un error de 1 es otra cosa que ganar 4 con un error de 3. La media es la misma; lo que se puede creer, no.

**Por qué 5 %.** Es una costumbre, no una ley de la naturaleza. Significa aceptar una falsa alarma de cada veinte.

## 8. Los dos errores y la potencia

| | No hay nada | Sí hay algo |
|---|---|---|
| Dices «hay algo» | **Falsa alarma** | Acierto |
| Dices «no lo veo» | Acierto | **Se te escapa** |

**Por qué no puedes bajar los dos a la vez.** Es un detector de humo. Si lo haces más sensible, salta con las tostadas. Si lo haces menos, no avisa del incendio. Solo hay un arreglo: un detector mejor, es decir, **más datos independientes**.

**La potencia** es la probabilidad de ver el efecto si existe. Se suele pedir un 80 %.

**De dónde sale la fórmula.** Para no confundirte con cero necesitas estar a 1,96 errores. Pero justo ahí, la mitad de las veces te quedarías corto por mala suerte. Hay que añadir 0,84 errores para acertar 8 de cada 10. En total, el efecto debe medir **2,8 errores**. Con un IC de 0,05 y una dispersión de 0,20: (2,8 × 0,20 / 0,05)² ≈ **126 periodos**.

## 9. «No demostrado» no es «no existe»

**Por qué se confunden.** El programa da la misma respuesta en dos situaciones muy distintas: que no haya nada, o que el experimento sea demasiado pequeño para verlo. No encontrar las llaves a oscuras no prueba que no estén.

**Cómo distinguirlas:** mira el **ancho** del intervalo. Si es estrecho y está pegado al cero, has aprendido que el efecto, de existir, es pequeño. Si es ancho, no has aprendido nada.

## 10. Por qué un IC de 0,05 ya es bueno

**Qué es.** El IC mide si el orden de tu señal se parece al orden de las ganancias.

**Con números.** Con un IC de 0,05, si coges dos acciones al azar y apuestas por la que prefiere tu señal, aciertas el **51,6 %** de las veces. Casi una moneda.

**Por qué es tan bajo.** Lo que hace una acción en un mes depende sobre todo de noticias que aún no existen. Además, si una señal fácil acertara mucho, todos la usarían, y al comprar todos a la vez la oportunidad desaparecería.

**Por qué aun así sirve.** Un casino vive de una ventaja pequeña repetida muchas veces. Necesita lo mismo que tú: muchas apuestas **independientes** y costes menores que la ventaja.

## Cómo se encadenan

El azar no se elimina, se promedia (1 y 2). Solo se promedia lo que es independiente (3 a 5). Con eso se calcula un margen (6), se compara con cero (7) y se decide sabiendo que hay dos formas de equivocarse (8 y 9).

## Compruébalo sin mirar

1. ¿Por qué cuatro veces más datos reducen el error solo a la mitad?
2. ¿Por qué 500 acciones no son 500 datos?
3. Dos experimentos dicen «no significativo». ¿Qué miras para saber cuál te ha enseñado algo?

<details><summary>Respuestas</summary>

1. La suma del azar crece con √n mientras divides por n: queda 1/√n.
2. Comparten causas, y lo que comparten no se cancela al promediar.
3. El ancho del intervalo.
</details>
