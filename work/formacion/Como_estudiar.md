# Cómo estudiar este plan para aprenderlo de verdad

El código lo he escrito yo, y ahí está el riesgo: **leer algo claro da la sensación de saberlo, y no es lo mismo.** Lo sabes cuando puedes predecir qué va a salir antes de ejecutarlo.

Una [revisión de diez técnicas de estudio](https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html) puso arriba dos: **ponerse a prueba** y **repartir el estudio en varios días**. Releer, subrayar y resumir quedaron abajo. Esta guía se basa en las dos primeras.

## El método: cuatro pasos por nivel

1. **Entiende.** Lee la explicación una vez, sin código. Haz el ejemplo a mano, con papel y calculadora.
2. **Predice.** Antes de ejecutar algo, escribe qué crees que va a salir. Fallar aquí es donde más se aprende.
3. **Rompe.** Mete un error a propósito y adivina qué prueba lo va a detectar. Luego deshazlo con `git checkout -- <fichero>`.
4. **Explica.** Cierra todo y escribe la idea en cinco líneas, para alguien que no sabe del tema. Donde te atasques, vuelve.

No hace falta entender cada línea de Python. Sí **qué decide cada función y qué pasaría si decidiera lo contrario**.

## Una semana tipo (unas 5 horas)

| Día | Qué | Tiempo |
|---|---|---:|
| 1 | Leer la explicación y hacer el ejemplo a mano | 1 h |
| 2 | Leer el código junto al ejemplo. Ejecutar las pruebas | 1 h |
| 3 | Ejercicios: predecir y después comprobar | 1 h |
| 4 | Romper el código | 1 h |
| 5 | Una lectura del plan (★) y explicar la idea sin mirar | 45 min |
| 6 | Repaso: una pregunta de cada nivel anterior, sin mirar | 15 min |

Son cinco sesiones y un repaso corto. Cinco días sueltos valen más que cinco horas seguidas un domingo.

**Cuándo pasar de nivel:** cuando respondas a sus preguntas sin mirar, dos días después de haberlo estudiado.

**Tu calendario:** ya hay tres niveles escritos, pero no los estudies a la vez.

| Semana | Nivel |
|---|---|
| 1 | 0, los datos |
| 2 y 3 | 1, el motor |
| 4 y 5 | 2, la estadística |

---

## Nivel 0: los datos

**Lee:** `nivel0/nivel0_informe.md`.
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

**Lee:** `nivel1/nivel1_explicacion.md`, y luego `motor_bt.py`. Empieza por el bucle `for i in range(n)`: son los tres pasos.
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

**Lee:** `nivel2/nivel2_explicacion.md`, y luego la función `medir_media`: el resto se apoya en ella.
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

## Qué leer

Una lectura por nivel, durante la semana en que lo estudias:

| Nivel | Lectura |
|---|---|
| 1 | Arnott, Harvey y Markowitz, [*A Backtesting Protocol in the Era of Machine Learning*](https://people.duke.edu/~charvey/Research/Published_Papers/P138_A_backtesting_protocol.pdf) |
| 2 | Lakens, [*Improving Your Statistical Inferences*](https://lakens.github.io/statistical_inferences): capítulos 1 (valores p), 7 (intervalos) y 8 (tamaño de muestra). Es libre |

Están en inglés. Las demás lecturas del plan pueden esperar.

## Cómo usar a Claude sin que te haga el trabajo

- **Pídele que te pregunte**, no que te explique: «hazme cinco preguntas del Nivel 1, de una en una, y corrígeme».
- **Cuéntale tu predicción** antes de pedir la respuesta.
- **Explícale tú el tema** y pídele que busque el fallo.
- Si no entiendes algo, pide **otro ejemplo con números**, no la misma explicación más larga.
