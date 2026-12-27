# Cómo estudiar este plan para aprenderlo de verdad

El código lo he escrito yo, y ahí está el riesgo: **leer algo claro da la sensación de saberlo, y no es lo mismo.** Lo sabes cuando puedes predecir qué va a salir antes de ejecutarlo.

Una [revisión de diez técnicas de estudio](https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html) puso arriba dos: **ponerse a prueba** y **repartir el estudio en varios días**. Releer, subrayar y resumir quedaron abajo. Esta guía se basa en las dos primeras.

## El método: cuatro pasos por nivel

1. **Entiende.** Lee primero los **conceptos**, que cuentan qué es cada cosa y por qué ocurre, y después la explicación, que los aplica a tus datos. Sin código. Haz el ejemplo a mano, con papel y calculadora.
2. **Predice.** Antes de ejecutar algo, escribe qué crees que va a salir. Fallar aquí es donde más se aprende.
3. **Rompe.** Mete un error a propósito y adivina qué prueba lo va a detectar. Luego deshazlo con `git checkout -- <fichero>`.
4. **Explica.** Cierra todo y escribe la idea en cinco líneas, para alguien que no sabe del tema. Donde te atasques, vuelve.

No hace falta entender cada línea de Python. Sí **qué decide cada función y qué pasaría si decidiera lo contrario**.

**Repite los experimentos de los conceptos:** `python comprobar_conceptos.py`, unos segundos y sin datos reales.

## Una semana tipo (unas 5 horas y cuarto)

| Día | Qué | Tiempo |
|---|---|---:|
| 1 | Leer los conceptos y, después, la explicación con su ejemplo a mano | 1 h 15 min |
| 2 | Leer el código junto al ejemplo. Ejecutar las pruebas | 1 h |
| 3 | Ejercicios: predecir y después comprobar | 1 h |
| 4 | Romper el código | 1 h |
| 5 | Una lectura del plan (★) y explicar la idea sin mirar | 45 min |
| 6 | Repaso: una pregunta de cada nivel anterior, sin mirar | 15 min |

Son cinco sesiones y un repaso corto. Cinco días sueltos valen más que cinco horas seguidas un domingo.

**Cuándo pasar de nivel:** cuando respondas a sus preguntas sin mirar, dos días después de haberlo estudiado.

**Tu calendario:** los siete niveles ya están escritos, pero no los estudies a la vez.

| Semana | Nivel | Si solo te quedas con una cosa |
|---|---|---|
| 1 | 0, los datos | Qué empresas faltan |
| 2 y 3 | 1, el motor | El orden de lo que pasa cada día |
| 4 y 5 | 2, la estadística | Cuántos datos independientes hay |
| 6 y 7 | 3, la hipótesis nula | Cuántas ideas se probaron |
| 8 | 4, los factores | Qué parte era solo mercado |
| 9 | 5, la validación | Qué días ocupa cada dato |
| 10 | 6, el protocolo | Escribir el criterio antes |

Si una semana no puedes, muévelo todo. Ir más rápido no ayuda; saltarse los ejercicios, tampoco.

---

## Nivel 0: los datos

**Lee:** `nivel0/nivel0_conceptos.md`, después `nivel0/nivel0_informe.md`.
**La idea en una frase:** un backtest solo puede usar lo que se sabía ese día, sobre todas las empresas que existían ese día.

**Ejercicio 1.** Una acción cierra a 100 €. Al día siguiente paga 2 € de dividendo y cierra a 99 €. ¿Cuánto has ganado? ¿Qué verías en una serie sin dividendos?

<details><summary>Solución</summary>

Has ganado un 1 %: tienes 99 € en acciones y 2 € cobrados. La serie sin dividendos muestra un −1 %.
</details>

**Ejercicio 2.** Una acción cierra a 300 €. Al día siguiente hace un split 2:1 y cierra a 155 €. ¿Has perdido la mitad?

<details><summary>Solución</summary>

No. Ahora tienes dos acciones de 155 €, 310 €: has ganado un 3,3 %. Sin ajustar el split, un backtest vería un −48 %.
</details>

**Ejercicio 3.** Alguien prueba una estrategia desde 2018 con las 500 empresas que hoy forman el S&P 500. ¿Qué falla, si los precios son todos correctos?

<details><summary>Solución</summary>

La lista. Muchas entraron después de 2018 **porque** habían subido, y no están las que se hundieron. En tus datos ese error regala unos 4,8 puntos al año.
</details>

**Rompe:** en `nivel0_auditoria_datos.py`, dentro de `total_contando_acciones`, borra `acciones *= split`. Predice si la rentabilidad saldrá más alta o más baja y ejecuta `python nivel0_auditoria_datos.py --sintetico`.

<details><summary>Solución</summary>

Mucho más baja: el precio baja a la mitad y a un tercio sin que tengas más acciones. El test sale en FALLO y la auditoría no se ejecuta.
</details>

---

## Nivel 1: el motor de backtest

**Lee:** `nivel1/nivel1_conceptos.md`, después `nivel1/nivel1_explicacion.md`, y luego `motor_bt.py`. Empieza por el bucle `for i in range(n)`: son los tres pasos.
**La idea en una frase:** el orden de lo que pasa cada día es la diferencia entre un backtest y una fantasía.

**Ejercicio 1.** Repite la tabla de los 1.000 € con un coste de 20 puntos básicos en vez de 10. Hazlo a mano y luego compruébalo.

<details><summary>Solución</summary>

1.000,00 → 998,00 → 1.097,80 → 1.097,60 → 1.152,48 €.
</details>

**Ejercicio 2.** En ese ejemplo, con 10 puntos básicos, ¿cuánto cambia el final si pones `retraso=0`? Piénsalo antes de probar.

<details><summary>Solución</summary>

Nada: 1.153,74 € en los dos casos. Los precios no se movieron el martes ni el jueves, así que da igual comprar un día antes. **Una prueba solo detecta un error si los datos lo ponen a prueba.** Con precios que se mueven todos los días sí cambiaría.
</details>

**Ejercicio 3.** Una estrategia gana un 15 % anual sin costes y cambia toda la cartera una vez a la semana. Cada operación cuesta un 0,10 %. ¿Cuánto queda, más o menos?

<details><summary>Solución</summary>

Cambiar toda la cartera es vender el 100 % y comprar el 100 %: un 0,20 % cada semana. Por 52 semanas, alrededor de un 10 % al año. Quedan unos 5 puntos.
</details>

**Rompe:** en `motor_bt.py`, sustituye `w = w * (1 + r) / (1 + ret[i])` por `pass`. ¿Qué has supuesto? ¿Qué prueba lo pilla?

<details><summary>Solución</summary>

Que los pesos no se mueven solos, es decir, que rebalanceas gratis cada día. Lo detectan, entre otras, la 3 (rotación a mano) y la 6 (las dos versiones).
</details>

---

## Nivel 2: ¿real o suerte?

**Lee:** `nivel2/nivel2_conceptos.md`, después `nivel2/nivel2_explicacion.md`, y luego la función `medir_media`: el resto se apoya en ella.
**La idea en una frase:** no importa cuántas filas tienes, sino cuántos datos independientes.

**Ejercicio 1.** Lanza una moneda 20 veces y apunta las caras. Repítelo cinco veces. ¿Cuánto cambia el porcentaje de una tanda a otra?

<details><summary>Solución</summary>

Es normal ver tandas entre el 30 % y el 70 %. Esa variación, con una moneda perfecta, es el error estándar: √(0,5 × 0,5 / 20) = 11 puntos.
</details>

**Ejercicio 2.** Tienes 8 años de datos y una señal que predice a 120 días. Sin ejecutar nada, ¿cuántos periodos independientes hay?

<details><summary>Solución</summary>

8 × 252 / 120 ≈ 17. Da igual que la tabla tenga medio millón de filas. El programa se niega a contestar porque con sus bloques, que son más largos, solo salen 4.
</details>

**Ejercicio 3.** Un amigo te enseña una estrategia que gana 4 puntos al año al índice, con un error estándar de 3. ¿Qué le dices?

<details><summary>Solución</summary>

t = 1,3, y el intervalo va más o menos de −2 a +10. Puede ser buena o puede ser suerte: sus datos no lo distinguen. **«No está demostrado» no es lo mismo que «no funciona».**
</details>

**Rompe:** en `medir_media`, cambia la línea `largo = ...` por `largo = 1`. ¿Qué prueba falla, y por qué?

<details><summary>Solución</summary>

`test_solapamiento`, porque vuelve a tratar cada fecha como un dato nuevo y ve señales donde no las hay. También la del n efectivo y la de muestras demasiado cortas.
</details>

---

## Nivel 3: la hipótesis nula

**Lee:** `nivel3/nivel3_conceptos.md`, después `nivel3/nivel3_explicacion.md`, y luego `igualar_medias`, `barajar_bloques` y `p_valor`. Son diez líneas entre las tres.
**La idea en una frase:** un resultado no significa nada hasta saber qué sale cuando no hay nada y cuántas veces se intentó.

**Ejercicio 1.** Pruebas 10 ideas inútiles. ¿Qué probabilidad hay de que al menos una parezca buena al 5 %?

<details><summary>Solución</summary>

1 − 0,95¹⁰ = 40 %.
</details>

**Ejercicio 2.** Fabricas 199 mercados sin señal. En 9 de ellos sale un Sharpe igual o mejor que el tuyo. ¿Cuál es el valor p?

<details><summary>Solución</summary>

(1 + 9) / (1 + 199) = 0,05. Se suma uno porque tu resultado también es uno de los posibles; así nunca sale un cero, que sería presumir de una certeza que no tienes.
</details>

**Ejercicio 3.** Alguien te enseña una estrategia con un Sharpe de 0,9 y dice que es la mejor de 20. Con la tabla del nivel, ¿te impresiona? ¿Qué le preguntas?

<details><summary>Solución</summary>

No mucho: la mejor de 20 ideas inútiles suele dar 0,6, y pasa de 1,03 en 5 de cada 100 casos. Le preguntaría si de verdad fueron 20, contando las variantes que descartó por el camino.
</details>

**Rompe:** en `calibracion_nula.py`, haz que `igualar_medias` devuelva `ret` sin cambios. ¿Qué prueba falla y qué significa?

<details><summary>Solución</summary>

`test_barajar_no_quita_la_senal_si_no_se_igualan_las_medias`. Significa que los mercados «sin señal» sí la tienen: las acciones que más suben siguen siendo las mismas.
</details>

---

## Nivel 4: factores y atribución

**Lee:** `nivel4/nivel4_conceptos.md`, después `nivel4/nivel4_explicacion.md`. Del código basta con entender qué entra y qué sale de `atribuir`.
**La idea en una frase:** antes de llamar habilidad a una ganancia, réstale lo que habría dado un ETF.

**Ejercicio 1.** El efectivo da un 3 %, la bolsa un 10 % y tu cartera un 9 %, con beta 0,5. ¿Cuál es tu alfa? ¿Lo hiciste peor que la bolsa?

<details><summary>Solución</summary>

La bolsa dio 7 puntos sobre el efectivo; con beta 0,5 te tocaban 3,5. Sacaste 6. Alfa = 2,5 puntos. Ganaste menos que la bolsa, pero más de lo que correspondía a tu riesgo.
</details>

**Ejercicio 2.** Una cartera tiene un alfa del 5 % con t = 3,4. ¿Qué es lo primero que haces?

<details><summary>Solución</summary>

Revisar los datos. Es justo el caso de la lista de miembros de hoy aplicada hacia atrás. La t descarta la suerte, no un error.
</details>

**Ejercicio 3.** Un fondo de empresas pequeñas gana al S&P 500 cinco años seguidos. ¿Qué puede estar pasando?

<details><summary>Solución</summary>

Que las pequeñas hayan subido más que las grandes. Hay que compararlo con un índice de pequeñas: si lo iguala, es el factor tamaño y no habilidad del gestor.
</details>

**Rompe:** en `atribuir`, cambia `np.ones(n)` por `np.zeros(n)`. Antes de ejecutar: ¿qué estás obligando a que valga cero?

<details><summary>Solución</summary>

El alfa: esa columna de unos es la que lo recoge. El programa ni siquiera llega a calcular, porque una columna de ceros no aporta nada y salta el aviso de factores repetidos. Fallan casi todas las pruebas.
</details>

---

## Nivel 5: la validación temporal

**Lee:** `nivel5/nivel5_conceptos.md`, después `nivel5/nivel5_explicacion.md`, y luego `cv_purgada`. Lo importante es una sola línea: `entrena = ...`.
**La idea en una frase:** un dato no ocurre en un día, ocupa todos los días que tarda en saberse su resultado.

**Ejercicio 1.** Rentabilidad a 5 días, un día de retraso, y el examen va del día 51 al 60. ¿Cuál es el último día que sirve antes del examen, y el primero después, sin embargo?

<details><summary>Solución</summary>

Cada dato ocupa de t a t + 6. Antes: t + 6 < 51, hasta el **44**. Después: el último del examen llega al 66, así que desde el **67**.
</details>

**Ejercicio 2.** Un tutorial obtiene un IC de 0,30 usando `KFold(shuffle=True)` con rentabilidades a 20 días. ¿Qué opinas?

<details><summary>Solución</summary>

Que está midiendo la fuga. En nuestro experimento, ese método da 0,32 con una señal que no predice nada.
</details>

**Ejercicio 3.** ¿Por qué con rentabilidades a 120 días la purga duele mucho más que a 5 días?

<details><summary>Solución</summary>

Porque se tiran unos 120 días a cada lado de cada examen, en vez de 5. Con 8 años y 5 partes se pierde alrededor de una octava parte de los datos en cada una. Es otra forma de ver que a 120 días hay poca información.
</details>

**Rompe:** en `cv_purgada`, cambia `largo = retraso + horizonte` por `largo = 0`. ¿Qué prueba lo detecta?

<details><summary>Solución</summary>

`test_ningun_tramo_se_pisa` y `test_revisar_pilla_a_los_que_no_purgan`. Fíjate en que `test_una_senal_inutil` puede seguir pasando: la fuga de los bordes es pequeña en ese ejemplo. **Que el resultado parezca correcto no demuestra que el método lo sea.**
</details>

---

## Nivel 6: el protocolo de investigación

**Lee:** `nivel6/nivel6_conceptos.md`, después `nivel6/nivel6_explicacion.md` y `hipotesis/001_cambio_de_mes.md` entero.
**La idea en una frase:** decide qué te haría cambiar de opinión antes de ver el resultado.

**Ejercicio 1.** «El oro protege en las crisis». ¿Por qué no sirve como predicción? Reescríbela.

<details><summary>Solución</summary>

No se puede fallar: ¿qué es proteger, y qué es una crisis? Una versión válida: «en los meses en que el S&P 500 cae más de un 5 %, la rentabilidad media del oro es mayor que cero».
</details>

**Ejercicio 2.** Un experimento da un intervalo de −0,06 a 0,08, y otro, de −0,40 a 0,50. Buscabas un efecto de 0,15. ¿Dicen lo mismo?

<details><summary>Solución</summary>

No. El primero descarta tu efecto: 0,15 queda fuera. El segundo no dice nada: caben el 0,15, el cero y lo contrario.
</details>

**Ejercicio 3, el examen final.** Copia la plantilla como `002_...md` y escribe una hipótesis tuya, hasta «Número de variantes». **No la ejecutes.** Enséñasela antes a Claude y pídele que busque cómo podrías hacer trampas con ese plan.

**Rompe:** no hay código que romper. Abre el prerregistro 001 y busca su punto más débil.

<details><summary>Una respuesta posible</summary>

El porqué: el plan reconoce que nadie sabe por qué debería funcionar. Un efecto sin explicación tiene más papeletas de ser casualidad. También se elige porque es famoso, y los efectos famosos son los que salieron bien.
</details>

---

## Qué leer

Una lectura por nivel, durante la semana en que lo estudias:

| Nivel | Lectura |
|---|---|
| 1 | Arnott, Harvey y Markowitz, [*A Backtesting Protocol in the Era of Machine Learning*](https://people.duke.edu/~charvey/Research/Published_Papers/P138_A_backtesting_protocol.pdf) |
| 2 | Lakens, [*Improving Your Statistical Inferences*](https://lakens.github.io/statistical_inferences): capítulos 1 (valores p), 7 (intervalos) y 8 (tamaño de muestra). Es libre |
| 3 | Bailey y López de Prado, [*The Deflated Sharpe Ratio*](https://papers.ssrn.com/abstract=2460551) |
| 4 | Ang, *Asset Management* (2014), capítulos 1 a 4. Es un libro de pago |
| 5 | López de Prado, *Advances in Financial Machine Learning* (2018), capítulo 7. Es un libro de pago |
| 6 | Volver a leer a Arnott, Harvey y Markowitz. Ahora se entiende de otra manera |

Están en inglés. Las demás lecturas del plan pueden esperar.

## Cómo usar a Claude sin que te haga el trabajo

- **Pídele que te pregunte**, no que te explique: «hazme cinco preguntas del Nivel 1, de una en una, y corrígeme».
- **Cuéntale tu predicción** antes de pedir la respuesta.
- **Explícale tú el tema** y pídele que busque el fallo.
- Si un concepto no te convence, pregúntale **«¿y por qué ocurre eso?»** hasta llegar a algo que te parezca evidente.
- Si no entiendes algo, pide **otro ejemplo con números**, no la misma explicación más larga.

## Cómo saber que has terminado

Con el plan cerrado, tienes que poder hacer esto:

1. Ante unos datos, decir **qué falta** y a quién perjudica.
2. Ante un backtest ajeno, encontrar **qué sabía antes de tiempo**.
3. Ante una señal, decir **si los datos pueden contestar**, antes de medir.
4. Ante un buen resultado, preguntar **cuántos intentos hubo**.
5. Ante una ganancia, separar **mercado, factores y lo que queda**.
6. Entregar un «no ha funcionado» **sin sentir que has perdido el tiempo**.

La hipótesis 001 es un ejemplo del último punto.
