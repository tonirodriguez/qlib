# Nivel 4, los conceptos: por qué ganar no significa acertar

Léelo **antes** que `nivel4_explicacion.md`.

## 1. Dos clases de riesgo

**Qué son.** El **propio** es lo que le pasa a una sola empresa: un juicio, un buen producto. El **de mercado** es lo que les pasa a todas: una recesión, una subida de tipos.

**Por qué uno desaparece y el otro no.** Los sustos propios son distintos en cada empresa y se compensan al juntarlas. Los de mercado llegan a la vez, y no hay nada que los compense. Es la independencia del Nivel 2, vista desde la cartera.

**Con números.** El mercado tiene una volatilidad del 16 %, y cada empresa añade un 30 % propio:

| Acciones | Volatilidad de la cartera |
|---:|---:|
| 1 | 34 % |
| 10 | 18,6 % |
| 100 | 16,3 % |
| Infinitas | 16 % |

**La lección:** con muchas acciones, casi todo lo que te pasa es mercado.

## 2. La prima de riesgo

**Qué es.** Lo que la bolsa da de más, a la larga, sobre el efectivo.

**Por qué existe.** La bolsa se hunde justo cuando la gente pierde el trabajo. Nadie aceptaría eso gratis: se compra solo si está lo bastante barata como para compensar. Esa compensación es la prima.

**Por qué el riesgo propio no se paga.** Puedes quitártelo comprando más empresas. Nadie te compensa por un riesgo que es fácil evitar.

**Lo que no dice:** que esté garantizada. Si fuera segura, no sería una recompensa por arriesgar.

## 3. La beta

**Qué es.** Cuánto se mueve tu cartera cuando el mercado se mueve un 1 %. Con beta 1,2, sube o baja un 1,2 % de media.

**Por qué unas empresas tienen más que otras.**

- **Lo que venden.** En una crisis se deja de comprar coches, no pan.
- **La deuda.** Una empresa tiene 100 € en activos, 50 de deuda y 50 de los accionistas. Si los activos bajan un 10 %, quedan 90, la deuda sigue en 50 y a los accionistas les quedan 40. **Un 10 % se ha convertido en un 20 %.**

**Por qué no es mérito.** Cualquiera obtiene beta 1,2 con un ETF y un poco de deuda.

## 4. El alfa

**Qué es.** Lo que queda de tu rentabilidad al descontar lo que daba tu riesgo.

**Por qué es tan escaso.** Entre todos los inversores tienen todas las acciones: **son** el mercado. Si uno gana más que el mercado, otro gana menos. Antes de costes, la gestión activa en conjunto da lo mismo que el índice; después de costes, menos. Es [un argumento de William Sharpe](https://web.stanford.edu/~wfsharpe/art/active/active.htm), y no necesita ninguna teoría: es una suma. Tiene [matices](https://ideas.repec.org/a/taf/ufajxx/v74y2018i1p21-36.html), porque el mercado cambia de composición y el índice también tiene que operar.

**La pregunta que obliga a hacerse:** si tú ganas de más, ¿quién está ganando de menos?

## 5. Los factores

**Qué son.** Rasgos que comparten muchas acciones y que las hacen moverse juntas: ser pequeñas, baratas, venir subiendo.

**Por qué dan dinero algunas veces.** Hay tres explicaciones, y no se excluyen:

1. **Es otro riesgo.** Las empresas pequeñas aguantan peor una crisis, y exigen compensación.
2. **Es un error humano que se repite.** Si la gente tarda en reaccionar a las noticias, lo que sube sigue subiendo un tiempo. Es una explicación habitual del momentum.
3. **Es casualidad.** Se buscaron cientos y se publicaron los que salieron (Nivel 3).

**Por qué hay que descontarlos.** Si tu cartera gana porque lleva empresas pequeñas, un ETF de pequeñas habría hecho lo mismo por casi nada.

## 6. La regresión: cómo se separa

**Qué es.** Dibujas un punto por día: en horizontal, lo que hizo el mercado; en vertical, lo que hiciste tú. Después trazas la recta que mejor pasa entre los puntos.

- **La inclinación es la beta:** cuánto subes tú por cada punto que sube el mercado.
- **La altura en el cero es el alfa:** lo que ganas cuando el mercado no hace nada.

**Con números.** Cuatro periodos, en puntos sobre el efectivo:

| Mercado | Tú |
|---:|---:|
| −2 | −2 |
| 0 | 1 |
| 2 | 2 |
| 4 | 5 |

1. Medias: 1 el mercado y 1,5 tú.
2. Beta = 22 / 20 = **1,1**. El 22 es la suma de multiplicar cada desviación tuya por la del mercado. El 20 es la suma de las del mercado al cuadrado.
3. Alfa = 1,5 − 1,1 × 1 = **0,4**.

**Por qué la recta y no una resta.** Restar el mercado supone que tu beta es 1. La recta la calcula.

## 7. El R²

**Qué es.** Qué parte de tus subidas y bajadas se explica por los factores. En el ejemplo, el 97 %.

**Por qué importa.** Con un R² del 97 % y comisiones altas, estás pagando a un gestor por algo que casi es un índice.

**Lo que no dice:** si ganas o pierdes. Un R² alto con un alfa negativo es perfectamente posible.

## 8. El factor olvidado

**Qué es.** Si no mides algo que influye, la cuenta se lo atribuye a otra cosa.

**Por qué ocurre.** La recta reparte la ganancia entre lo que le has dado. Lo que no tiene nombre va a parar al alfa. Se venden más helados cuando hay más ahogados; si no mides el calor, parecerá que los helados ahogan.

**Con números.** Tienes media cartera en bolsa y media en efectivo al 4 %. Si olvidas restar el efectivo, aparece un 2 % de alfa. Es solo el interés del banco.

**Por eso** el alfa no es «lo que hago bien», sino «lo que mi lista de factores no explica».

## 9. Un alfa seguro y falso a la vez

**Qué es.** El caso de `^GSPC` en tus datos: −1,5 % con una t de −10,8.

**Por qué sale una t tan enorme.** La t divide la diferencia entre lo que varía. `^GSPC` y `SPY` son casi idénticos cada día, salvo por los dividendos. Como la diferencia apenas varía, el error es diminuto y hasta un 1,5 % destaca.

**La lección:** la estadística contesta «¿es casualidad?». No es casualidad: es un defecto del dato, y está ahí todos los días. **Los errores sistemáticos son los más «significativos» de todos.**

## 10. Errores que se arrastran (HAC)

**Qué es.** Una forma de calcular el error cuando los días no son independientes.

**Por qué hace falta.** Tras un día nervioso suele venir otro, y a veces lo que pasa hoy continúa mañana. Si se tratan como datos nuevos, el error sale demasiado pequeño, como en los solapamientos del Nivel 2. HAC mira cuánto se parecen los días cercanos y lo corrige.

## Cómo se encadenan

Hay un riesgo que se paga (1 y 2). La beta mide cuánto llevas (3). Hay otros parecidos (5). La regresión los separa (6 y 7) y a lo que sobra lo llama alfa (4). Ese sobrante puede ser mérito, un factor olvidado (8) o un dato roto (9).

## Compruébalo sin mirar

1. ¿Por qué nadie te paga por el riesgo de tener una sola acción?
2. ¿Por qué la deuda de una empresa sube su beta?
3. ¿Cómo puede un alfa tener una t de 10 y ser mentira?

<details><summary>Respuestas</summary>

1. Porque puedes eliminarlo gratis repartiendo.
2. La deuda no baja cuando bajan los activos, así que toda la pérdida cae sobre los accionistas.
3. Si un error de los datos se repite todos los días, es muy regular. La t premia lo regular, no lo verdadero.
</details>
