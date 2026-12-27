# Nivel 0, los conceptos: qué le pasa a un precio y por qué

Léelo **antes** que `nivel0_informe.md`. Aquí están las ideas; allí, lo que se encontró en tus datos.

Cada concepto sigue el mismo orden: qué es, por qué ocurre y qué pasa si lo ignoras.

## 1. La rentabilidad

**Qué es.** Lo que has ganado o perdido, en proporción a lo que tenías. De 100 € a 110 € es un +10 %.

**Por qué no se suma, se multiplica.** Cada día se gana o se pierde sobre lo que queda, no sobre lo que pusiste al principio. Si subes un 50 % y luego bajas un 50 %, no vuelves a 100 €:

- 100 € × 1,50 = 150 €
- 150 € × 0,50 = **75 €**

La bajada se aplicó a una cantidad mayor. Por eso las rentabilidades de muchos días se encadenan multiplicando.

**Si lo ignoras:** sumarías +50 y −50, y creerías que estás a cero cuando has perdido un 25 %.

## 2. El interés compuesto

**Qué es.** Ganar sobre lo ya ganado.

**Por qué importa tanto una diferencia pequeña.** Cada año, la diferencia trabaja sobre una base más grande que el anterior. En tus datos, las mismas empresas dieron un 13,77 % anual con dividendos y un 11,14 % sin ellos. Parece poco. Con 100 € durante nueve años:

- Al 13,77 %: 319 €.
- Al 11,14 %: 259 €.

**Si lo ignoras:** despreciarás errores de «solo» dos puntos al año. En plazos largos son enormes.

## 3. El split

**Qué es.** La empresa parte cada acción en varias. En un split 2:1, quien tenía una acción pasa a tener dos.

**Por qué el precio cae a la mitad.** La empresa vale lo mismo que ayer, pero repartida en el doble de trozos. Cortar una pizza en 16 porciones en vez de 8 no da más pizza: cada porción es la mitad.

**Por qué las empresas lo hacen.** Sobre todo para que cada acción sea más barata y manejable.

**Si lo ignoras:** el programa ve una caída del 50 % que nadie sufrió. Una estrategia que «compra lo que ha caído mucho» compraría splits.

## 4. El dividendo

**Qué es.** Dinero que la empresa saca de su caja y reparte entre los accionistas.

**Por qué el precio baja al pagarlo.** Ese dinero ya no está dentro. Si una acción vale 100 € y reparte 2 €, lo que queda vale unos 98 €. El accionista no ha perdido nada: tiene 98 € en acciones y 2 € en la mano.

En la práctica la bajada casi nunca se ve limpia, porque ese día el precio también se mueve por otras razones.

**Si lo ignoras:** cada dividendo parece una pequeña pérdida. La rentabilidad **de precio** solo mira la cotización. La rentabilidad **total** incluye los dividendos y es lo que gana de verdad quien los reinvierte.

## 5. El precio ajustado

**Qué es.** Una serie de precios retocada para que sus variaciones coincidan con lo que ganaste.

**Por qué se cambia el pasado y no el presente.** Hay que quitar el escalón que dejan el split o el dividendo. Se podría subir todo lo posterior o bajar todo lo anterior. Se suele bajar lo anterior para que el último precio coincida con el que ves hoy en pantalla.

**Con números.** Cierra a 100 €, reparte 2 € y queda en 98 €. Después sube a 102,90 €.

1. El factor es 98 / 100 = 0,98.
2. El 100 antiguo se convierte en 100 × 0,98 = 98.
3. La serie queda en 98, 98 y 102,90. Total: +5 %.

Compruébalo de otra manera: con los 2 € compras 0,0204 acciones más. Tienes 1,0204 × 102,90 = 105 €. También +5 %.

**La consecuencia que sorprende:** el precio ajustado de una fecha antigua **no es el que se pagó ese día**, y cambia cada vez que hay un dividendo nuevo. Sirve para rentabilidades, no para saber cuántas acciones podías comprar.

Tu dataset hace una variante: `$close` está ajustado y además dividido por el precio del primer día. Las variaciones son las mismas.

## 6. El sesgo de supervivencia

**Qué es.** Estudiar solo a los que siguen aquí.

**Por qué ocurre.** Nadie lo hace a propósito. Las bases de datos se construyen a partir de lo que existe hoy, y una empresa quebrada deja de tener cotización, página y quien la pida. **Desaparece justo por la razón que te interesa: que fue mal.**

**Con números.** Diez empresas. Ocho suben un 10 % y dos quiebran.

- Media de verdad: (8 × 10 − 2 × 100) / 10 = **−12 %**.
- Media de las que quedan: **+10 %**.

Los datos de las ocho son perfectos. El error está en las dos que no ves.

**Por qué castiga más a unas estrategias que a otras.** Comprar empresas hundidas parece magnífico si las que no se recuperaron no están. Cuanto más arriesgado es lo que compras, más empresas faltan.

## 7. El sesgo de selección en un índice

**Qué es.** Usar hacia atrás una lista que se hizo después.

**Por qué ocurre.** Es distinto del anterior, aunque se suman. Para entrar en el S&P 500 hay que ser grande, y una empresa se hace grande **porque su acción ha subido**. La lista de hoy es, en parte, la lista de quienes subieron. Aplicarla en 2018 es como elegir hoy a los ganadores de la lotería de 2018.

**En tus datos:** 4,8 puntos al año de ganancia ficticia. Incluye los dos efectos.

**Cómo se evita:** usando la composición de cada fecha, *point in time* en inglés.

## 8. Los huecos: al azar o con motivo

**Qué es.** Un hueco es un día sin dato. La pregunta no es cuántos hay, sino **por qué faltan**.

**Por qué cambia tanto.** Piensa en una encuesta sobre salud. Si se pierden 100 formularios al azar, la media apenas cambia. Si faltan 100 porque esas personas estaban en el hospital, la media miente. En el primer caso falta información; en el segundo, falta **siempre la misma**.

**En tus datos:** el 98,9 % de los huecos está en 113 símbolos casi vacíos. Es el caso del hospital.

**Si lo ignoras:** mirarás el «8,5 % de huecos» y pensarás que un 91,5 % de datos es suficiente.

## 9. Mirar al futuro (*look-ahead*)

**Qué es.** Usar en una decisión algo que ese día aún no se sabía.

**Por qué se cuela tan fácil.** Tú tienes toda la tabla delante, y para el ordenador el futuro es una fila más. Nada le avisa de que en 2019 no podía leer la de 2020.

**El ejemplo del relleno.** Una acción cotiza a 10 €, está tres días sin dato y vuelve a 15 €.

- Rellenar con el último precio conocido (10 €) es lo que sabía cualquiera esos días.
- Rellenar con el siguiente (15 €) coloca el 15 tres días antes de que existiera. El backtest «gana» un 50 % que nadie podía prever.

**La regla:** para cada dato, pregúntate en qué momento lo habría sabido una persona.

## 10. Un símbolo no es una empresa

**Qué es.** El símbolo (FB, META) es una etiqueta. La empresa es lo que hay detrás.

**Por qué se separan.** Las empresas cambian de nombre, se fusionan y se van. La bolsa **reutiliza** los símbolos que quedan libres. Así, una empresa puede tener dos símbolos, y un símbolo, dos empresas.

**Si lo ignoras:** partirás en dos la historia de una y pegarás la de dos que no tienen nada que ver.

## Cómo se encadenan

Los conceptos 1 a 5 contestan a **¿este precio dice lo que se ganó?** Los conceptos 6 a 10 contestan a **¿están todos, y se sabía entonces?** La primera pregunta tiene arreglo con cuentas. La segunda, muchas veces, solo con datos mejores. Por eso va antes que todo lo demás: ningún nivel posterior corrige unos datos que mienten.

## Compruébalo sin mirar

1. ¿Por qué baja el precio al pagar un dividendo, si la empresa no ha hecho nada malo?
2. ¿Qué diferencia hay entre los conceptos 6 y 7?
3. ¿Por qué el precio ajustado de 2020 puede ser distinto si lo descargas hoy o dentro de un año?

<details><summary>Respuestas</summary>

1. El dinero sale de la caja: la empresa vale justo eso menos.
2. En el 6 faltan las que murieron. En el 7 sobran, demasiado pronto, las que triunfaron.
3. Cada dividendo o split nuevo vuelve a retocar todo lo anterior.
</details>
