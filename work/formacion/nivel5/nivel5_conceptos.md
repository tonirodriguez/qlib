# Nivel 5, los conceptos: por qué el futuro se cuela en el examen

Léelo **antes** que `nivel5_explicacion.md`.

## 1. Aprender o memorizar

**Qué es.** Un modelo puede encontrar la regla o aprenderse los casos.

**Por qué no se distinguen con los datos de entrenamiento.** Quien se sabe el libro de memoria y quien lo entiende sacan un diez si les preguntas el libro. La diferencia aparece con una pregunta nueva.

**Por qué los modelos tienden a memorizar.** Se les pide reducir el error en esos datos, y la forma más segura de hacerlo es copiarlos, ruido incluido. Nadie les ha dicho qué parte es ruido. Es el sobreajuste del Nivel 3, hecho por una máquina.

## 2. Entrenamiento y examen

**Qué es.** Se guardan datos que el modelo no ve y se le examina con ellos.

**Por qué funciona.** El ruido de los datos nuevos es otro. Lo memorizado no sirve; la regla, sí.

**La condición que se olvida:** funciona **solo si el examen es de verdad nuevo**. El resto del nivel trata de cómo deja de serlo.

## 3. Un dato ocupa días, no un instante

**Qué es.** En «señal de hoy y ganancia a 20 días», la pregunta es de hoy, pero la respuesta se escribe durante los 20 días siguientes.

**Por qué se olvida.** En la tabla es una sola fila con una sola fecha. La tabla esconde que la respuesta llega hasta el mes que viene.

**La costumbre que lo arregla:** ver cada fila como un segmento, no como un punto. Si dos segmentos se pisan, comparten respuesta.

## 4. La fuga

**Qué es.** Que el entrenamiento contenga parte de las respuestas del examen.

**Por qué ocurre al barajar.** Si repartes los días al azar, el martes cae en el examen y el lunes en el entrenamiento. Hacen falta **dos** cosas a la vez para que eso engañe:

1. **La respuesta es casi la misma**, porque los 20 días se solapan.
2. **La pregunta es casi la misma**, porque la señal cambia despacio.

El modelo busca el caso más parecido, encuentra el lunes y copia su respuesta. Parece que predice, y solo recuerda.

**La prueba.** Repetí el experimento del nivel quitando una pieza cada vez, siempre con una señal que no predice nada:

| Señal | Ganancia medida a | IC que «descubre» |
|---|---|---:|
| Cambia despacio | 20 días, se solapa | **0,314** |
| Cambia despacio | 1 día, no se solapa | 0,003 |
| Nueva cada día | 20 días, se solapa | 0,004 |
| Nueva cada día | 1 día, no se solapa | 0,005 |

Son medias de 8 mercados, con un error de hasta 0,006. Solo la primera fila engaña, y es justo el caso normal en bolsa: casi todas las señales cambian despacio y casi todos medimos a varios días.

**Por qué los manuales no avisan.** Se escribieron para fotos o pacientes, donde una fila no sabe nada de la siguiente. Ahí barajar es correcto.

## 5. La purga

**Qué es.** Quitar del entrenamiento los datos cuyo segmento pisa el examen.

**Por qué se quitan del entrenamiento y no del examen.** El examen es lo que quieres medir, y tiene que quedar entero. Se sacrifica material de estudio.

**Por qué cuesta más con horizontes largos.** El segmento es más largo y pisa más. Es el precio de medir a 120 días, igual que en el Nivel 2 lo era tener pocos datos.

## 6. El embargo

**Qué es.** Dejar además unos días vacíos **después** del examen.

**Por qué, si la purga ya quitó los solapes.** La purga ataca la primera mitad de la fuga, la respuesta compartida. Queda la segunda: al terminar el examen, las señales siguen casi igual que el día anterior. Con rentabilidades de puro azar eso no basta para engañar, como muestra la segunda fila de la tabla. Pero en un mercado real lo que ocurre un día puede arrastrarse a los siguientes, y entonces sí. El embargo espera a que ese parecido se apague.

**Por qué no se sabe cuánto hace falta.** Depende de lo despacio que cambien tus señales. Es un margen de prudencia, no un número exacto.

## 7. Contar en días, no en filas

**Qué es.** Con 500 acciones hay 500 filas por día.

**Por qué es un fallo tan común.** Las herramientas generales cuentan filas, porque no saben que existe el tiempo. Un hueco de «20» son 20 filas: menos de una mañana. No da ningún error, y el código parece correcto.

## 8. Validación cruzada

**Qué es.** Partir los datos en, por ejemplo, cinco trozos y examinar cada uno con un modelo entrenado en los demás.

**Por qué no basta un solo examen.** Un único periodo puede ser raro, como 2020. Cinco exámenes te enseñan también **cuánto cambia** el resultado, que es la pregunta del Nivel 2.

**Por qué es legítimo entrenar con datos posteriores.** No simula lo que habrías ganado. Pregunta otra cosa: si la relación aparece también en periodos que el modelo no ha visto. Para eso vale, siempre que haya purga.

## 9. Avance temporal (*walk-forward*)

**Qué es.** Entrenar solo con el pasado, examinar lo siguiente, avanzar y repetir.

**Por qué es la más realista.** Es lo que harías de verdad: cada mañana solo tienes lo anterior.

**Por qué no se usa siempre.** Al principio entrena con poco, y recorre la historia en un único orden. Es un solo camino, y puede haber tenido suerte.

## 10. El examen se gasta

**Qué es.** Cada vez que miras el resultado y cambias algo, el examen pierde valor.

**Por qué, si el modelo nunca lo ve.** Lo ves **tú**. Si te quedas con la versión que mejor sale, estás ajustando al examen a mano. Es el Nivel 3: el mejor de muchos intentos.

**Por eso** conviene guardar un último periodo sin tocar y mirarlo una sola vez.

## 11. La fuga al preparar los datos

**Qué es.** El futuro entra antes de repartir, al calcular la señal.

**El ejemplo típico.** «Compro cuando el precio está por debajo de su media». Si esa media es la de **todo el periodo**, incluye los precios que aún no han ocurrido. Si hoy el precio está por debajo de ella, es en parte porque **después** subió y tiró de la media hacia arriba. La señal ya lleva dentro la respuesta.

**Con números.** En 4.000 mercados al azar, donde no se puede ganar nada:

| Media usada | Ganancia media (en movimientos de un día típico) |
|---|---:|
| La de todo el periodo | **+20,4** |
| La de los días ya pasados | +0,7, con un error de 0,5: compatible con cero |

**Por qué la purga no lo arregla.** Cuando repartes los datos, el futuro ya está dentro de cada fila.

## 12. El mercado cambia

**Qué es.** La relación que funcionó puede dejar de hacerlo.

**Por qué ocurre.** Cambian las reglas, los tipos de interés y los participantes. Además, al contrario que en física, **el objeto estudiado reacciona**: si muchos usan una señal, la agotan. Los átomos no leen artículos.

**La consecuencia:** ni la validación perfecta garantiza el futuro. Demuestra que la relación existió, no que vaya a seguir.

## Cómo se encadenan

Hay que examinar con algo nuevo (1 y 2). En bolsa, «nuevo» es difícil porque los datos ocupan tiempo (3) y se filtran (4). La purga, el embargo y contar en días lo arreglan (5 a 7). Después se elige cómo examinar (8 y 9), sin olvidar las dos puertas de atrás: tú mismo (10) y la preparación (11).

## Compruébalo sin mirar

1. ¿Qué dos cosas tienen que ocurrir a la vez para que barajar engañe?
2. ¿Por qué hay embargo después del examen, si ya has purgado?
3. ¿Cómo puede gastarse un examen que el modelo nunca ha visto?

<details><summary>Respuestas</summary>

1. Que la respuesta se solape y que la señal cambie despacio.
2. Porque los días siguientes se parecen a los últimos del examen, y en un mercado real algo de lo que ocurrió puede arrastrarse.
3. Porque tú eliges el modelo mirando su nota.
</details>
