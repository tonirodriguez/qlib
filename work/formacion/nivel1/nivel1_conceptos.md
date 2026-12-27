# Nivel 1, los conceptos: qué pasa dentro de un backtest y por qué

Léelo **antes** que `nivel1_explicacion.md`, que trae el ejemplo de los 1.000 € y las pruebas.

## 1. Qué es un backtest y qué no

**Qué es.** Una simulación: aplicas una regla a precios pasados y cuentas cuánto habrías tenido.

**Por qué suele salir mejor que la realidad.** Los errores no se reparten por igual. Los que empeoran el resultado los buscas, porque te extraña que vaya mal. Los que lo mejoran te gustan, y no los buscas. Así solo sobreviven los errores a favor.

**La consecuencia:** un backtest puede **descartar** una idea mala. Por sí solo no demuestra que una sea buena.

## 2. El retraso de un día

**Qué es.** Decides con el cierre de hoy y compras mañana.

**Por qué es necesario.** Para conocer el cierre del lunes tiene que haber cerrado el lunes. En ese momento el mercado ya no te vende a ese precio. Es como querer apostar cuando el partido ha terminado.

En la vida real podrías operar en la subasta de cierre con el precio de unos minutos antes. El retraso de un día es la opción prudente.

## 3. Por qué hacer trampa por un solo día gana tanto

El motor tramposo del nivel ganaba un 13.276 % al año con precios al azar. Parece imposible, pero sale de una cuenta sencilla.

**Con números.** Dos acciones. Cada día, cada una sube o baja un 1 % a cara o cruz.

| A | B | La mejor del día |
|---:|---:|---:|
| +1 % | +1 % | +1 % |
| +1 % | −1 % | +1 % |
| −1 % | +1 % | +1 % |
| −1 % | −1 % | −1 % |

Si eliges **después** de verlas, ganas en tres casos de cuatro: un 0,5 % al día de media. En 252 días eso es alrededor de un **+250 % al año**. Si eliges **antes**, ganas en la mitad: cero.

**Por qué ocurre.** El máximo de varios números al azar es casi siempre alto. Elegir después de mirar convierte el ruido en beneficio. Cuantas más acciones, más alto el máximo. Volverás a ver esta idea en el Nivel 3.

**Señal de alarma:** un resultado espectacular y muy regular casi siempre es esto.

## 4. La deriva de los pesos

**Qué es.** El peso de cada acción en tu cartera cambia solo, sin que hagas nada.

**Por qué ocurre.** El peso es una fracción: lo que vale la acción entre lo que vale todo. Si una crece más que el resto, su parte crece.

**Con números.** 500 € en A y 500 € en B. A sube un 20 %. Tienes 600 € y 500 €, 1.100 € en total. A pesa 600 / 1.100 = **54,5 %**.

**Si lo ignoras:** un programa que multiplica cada día por los mismos pesos está vendiendo un poco de A y comprando un poco de B todos los días, gratis. Nadie te haría ese favor.

## 5. El rebalanceo

**Qué es.** Volver a los pesos que querías.

**Por qué se hace.** Sin él, la cartera acaba siendo sobre todo lo que más ha subido, y su riesgo ya no es el que elegiste. Rebalancear **controla el riesgo**. No garantiza ganar más: si lo que sube sigue subiendo, habrás vendido pronto.

## 6. La rotación y los costes

**Qué es.** La rotación mide qué parte de la cartera cambias. Cada cambio se paga dos veces: al vender y al comprar.

**Por qué operar cuesta, aunque el bróker diga «sin comisiones».**

- **Comisión:** lo que cobra el intermediario.
- **Horquilla:** siempre hay un precio para comprar y otro, algo menor, para vender. Quien te da la contrapartida vive de esa diferencia.
- **Impacto:** si compras mucho, agotas las ofertas baratas y pagas las siguientes.

**Por qué un coste diminuto se vuelve enorme.** Se paga cada vez, y se acumula igual que el interés compuesto, pero en contra. Cambiar toda la cartera a un 0,10 % por operación cuesta un 0,20 %:

| Cambias toda la cartera | Pierdes al año |
|---|---:|
| Una vez al mes | 2,4 % |
| Una vez a la semana | 10 % |
| Cada día | 40 % |

**La idea de fondo:** la ventaja de una estrategia es una esperanza. El coste es seguro.

## 7. La volatilidad y la raíz de 252

**Qué es.** Cuánto suele separarse la rentabilidad de un día de su media.

**Por qué se multiplica por √252 y no por 252.** Los días buenos y los malos se compensan en parte. Imagina que das pasos a derecha o izquierda a cara o cruz: tras 100 pasos no estás a 100 del origen, sino a unos 10. La distancia crece con la raíz del número de pasos. Un 1 % diario son 1 × √252 = **15,9 % al año**, no un 252 %.

**Cuándo falla:** si los días no son independientes entre sí. Es una aproximación, no una ley.

## 8. El arrastre de la volatilidad

**Qué es.** Con la misma media, lo que se mueve más acaba con menos dinero.

**Por qué ocurre.** Es el primer concepto del Nivel 0: cada pérdida se aplica a una base mayor o te deja una base menor.

- +10 % y −10 %: 1,10 × 0,90 = 0,99. Pierdes un 1 %.
- +20 % y −20 %: 1,20 × 0,80 = 0,96. Pierdes un 4 %.

La media es cero en los dos casos. **El doble de movimiento cuesta cuatro veces más.**

## 9. La peor caída (*drawdown*)

**Qué es.** Lo más que has perdido desde un máximo anterior.

**Por qué recuperarse cuesta más que caer.** Lo que queda es menos, y tiene que crecer más.

| Caes | Necesitas subir |
|---:|---:|
| 10 % | 11 % |
| 25 % | 33 % |
| 50 % | 100 % |

**Por qué mirarla además de la volatilidad.** La volatilidad no distingue diez días malos sueltos de diez seguidos. Tu cuenta, y tu paciencia, sí.

## 10. El Sharpe

**Qué es.** La ganancia por encima del efectivo dividida por la volatilidad: cuánto te pagan por cada unidad de susto.

**Por qué no basta con la rentabilidad.** Cualquiera puede ganar el doble endeudándose para invertir el doble. También duplica el riesgo. El Sharpe no cambia con ese truco, porque numerador y denominador crecen a la vez (si el préstamo cuesta lo mismo que rinde el efectivo). Por eso permite comparar estrategias distintas.

**Una referencia:** SPY dio 0,56 entre 2006 y 2026 en tus datos, contando el efectivo al 0 %.

**Lo que no ve:** las caídas raras y enormes que todavía no han ocurrido.

## 11. La prueba de respuesta conocida

**Qué es.** Dar al programa un caso cuya solución ya sabes.

**Por qué hace falta.** Con datos reales nadie sabe cuál es el resultado correcto, así que un error no se nota. Con un caso inventado sí se nota.

**La prueba de truncamiento** usa la misma idea. Corta los datos en una fecha y mira si cambia algo anterior. Si cambia, el pasado estaba leyendo el futuro. No ve las trampas que ocurren dentro del mismo día (concepto 3), porque ahí no hay nada que cortar.

## Cómo se encadenan

El orden del tiempo (2 y 3) decide si el resultado es **posible**. Los pesos y los costes (4 a 6) deciden si es **alcanzable**. La volatilidad, la caída y el Sharpe (7 a 10) lo **resumen**. Las pruebas (11) son la razón para creérselo.

## Compruébalo sin mirar

1. ¿Por qué elegir la mejor acción del día, después de verla, gana dinero aunque todo sea azar?
2. Una cartera cae un 20 %. ¿Cuánto tiene que subir para volver al principio?
3. ¿Por qué con el doble de volatilidad el arrastre es más del doble?

<details><summary>Respuestas</summary>

1. El máximo de varios números al azar tiende a ser alto, y lo eliges cuando ya lo conoces.
2. Un 25 %: 1 / 0,80 = 1,25.
3. Porque depende del cuadrado del movimiento: 0,10 × 0,10 = 1 %, y 0,20 × 0,20 = 4 %.
</details>
