# Nivel 3, los conceptos: por qué buscar mucho encuentra siempre algo

Léelo **antes** que `nivel3_explicacion.md`.

## 1. La hipótesis nula

**Qué es.** El punto de partida: «aquí no hay nada, solo azar».

**Por qué se empieza por ahí.** «Hay algo» es demasiado vago para hacer cuentas: ¿cuánto?, ¿desde cuándo? «No hay nada» sí es concreto, y permite calcular qué se vería. Es como un juicio: se presume inocencia no porque sea lo más probable, sino porque obliga a traer pruebas.

## 2. La distribución nula

**Qué es.** Todos los resultados que da el azar, y cada cuánto sale cada uno.

**Por qué hace falta.** Un Sharpe de 0,9 no es alto ni bajo por sí mismo. Medir 1,90 m es ser alto entre personas y bajo entre jirafas. La distribución nula es el grupo con el que te comparas.

**Por qué se fabrica en vez de usar una fórmula.** Las fórmulas suponen rentabilidades bien educadas. Las de verdad tienen sustos enormes, rachas de nervios y acciones que se mueven juntas. Es más seguro coger los datos reales y romper **solo** lo que quieres poner a prueba.

## 3. Barajar por bloques

**Qué es.** Cortar la historia en trozos y pegarlos en otro orden.

**Por qué destruye la señal.** Una señal une lo que pasó antes con lo que pasa después. Al cambiar el orden, el «después» ya no corresponde a ese «antes».

**Por qué trozos y no días sueltos.** Los días nerviosos vienen seguidos: tras un susto suele haber más sustos. Con días sueltos se perdería, y el mercado falso sería más tranquilo que el real.

**Por qué el mismo orden para todas las acciones.** Para que el día del pánico siga siendo el mismo para todas. Si no, se perdería que se mueven juntas.

**Por qué además hay que igualar las medias.** Barajar cambia el orden, pero no el total. Una acción que subió un 900 % lo sigue subiendo en cualquier orden, y elegir ganadoras seguiría funcionando. Eso no sería un mercado sin señal.

## 4. El valor p, y lo que no es

**Qué es.** Si no hubiera nada, qué parte de las veces saldría algo como lo tuyo o mejor.

**Por qué se confunde.** Queremos saber «¿qué probabilidad hay de que mi idea sea falsa?», y el p contesta a otra cosa. Se ve contando.

**Con números.** Pruebas 100 ideas. Solo 10 son buenas. Detectas 8 de cada 10 buenas, y das por buenas el 5 % de las malas.

- Buenas detectadas: 8.
- Malas que cuelan: 5 % de 90 = 4,5.
- De tus 12,5 «hallazgos», 4,5 son falsos: **el 36 %**, no el 5 %.

**Por qué ocurre.** Hay muchas más ideas malas que buenas. Un porcentaje pequeño de un grupo enorme puede competir con uno grande de un grupo pequeño.

## 5. Probar muchas veces

**Qué es.** Cada intento es otro boleto de la misma lotería.

**Por qué sube tan rápido.** La probabilidad de que **ninguna** engañe se multiplica en cada intento: 0,95 × 0,95 × 0,95... Con 20 ideas queda un 36 %. Así que hay un 64 % de que alguna engañe.

**Por qué no te sientes tramposo.** No has mentido en ninguna prueba. Cada una, por separado, es correcta. El engaño está en enseñar solo una.

## 6. El máximo del azar

**Qué es.** Lo que suele valer el mejor de varios resultados al azar. Es la trampa del Nivel 1, elegir después de mirar, pero con ideas en vez de acciones.

**Por qué crece con los intentos.** Con más tiradas es más fácil dar con una extrema. Medido en errores estándar:

| Ideas inútiles | La mejor suele estar a |
|---:|---:|
| 1 | 0 |
| 5 | 1,2 errores |
| 20 | 1,9 errores |
| 100 | 2,5 errores |

**Por qué luego crece despacio.** Los valores muy extremos son cada vez más raros. Pasar de 20 ideas a 100 añade menos que pasar de 1 a 5. Lo peligroso son **los primeros intentos**, los que nadie apunta.

**Aplicado al Sharpe.** El azar de un Sharpe anual es de más o menos 1 / √años. Con tus nueve años, 0,33. La mejor de 20 estaría en 1,9 × 0,33 ≈ **0,62**. En el experimento salió 0,59. La cuenta de servilleta y los 200 mercados dicen lo mismo.

## 7. La regresión a la media

**Qué es.** Lo mejor de hoy suele ser más normal mañana.

**Por qué ocurre.** No es un castigo. El mejor resultado lo es por dos motivos: algo de mérito y **bastante suerte**. El mérito se queda. La suerte se vuelve a sortear.

**Con números.** Inventa 20 estrategias cuyos méritos varían tanto como el azar o algo menos, y elige la de mejor Sharpe. De media habrás visto un 0,84, y su mérito verdadero será 0,37. **Menos de la mitad.**

**Lo verás en todas partes:** el fondo del año que decepciona al siguiente o el deportista que baja tras salir en portada.

## 8. El Sharpe deflactado

**Qué es.** La probabilidad de que tu Sharpe supere lo que daría el mejor intento de puro azar.

**Por qué necesita saber cuántas ideas probaste.** Ese listón depende de los intentos (concepto 6). Sin ese número no hay listón.

**Por qué mira también la forma de los datos.** Una estrategia que gana poco casi siempre y de vez en cuando pierde muchísimo enseña un Sharpe bonito hasta el día malo. Su Sharpe merece menos confianza.

## 9. El sobreajuste

**Qué es.** Aprenderse el ruido como si fuera la lección.

**Por qué ocurre.** Cada mando que ajustas (plazo, número de acciones, umbral) te deja adaptarte un poco más a **esta** historia. Con suficientes mandos encajas cualquier cosa, también lo que no se repetirá. Es un traje a medida para una foto: perfecto para esa postura e inútil al moverte.

**Cómo se nota:** cambias un poco un mando, de 250 a 230 días, y la ganancia se hunde. Algo real no suele ser tan delicado.

## Cómo se encadenan

Para juzgar un resultado hace falta saber qué da el azar (1 a 4). Si has buscado, la comparación es con **el mejor** del azar, no con uno cualquiera (5 y 6). Y lo que elijas así te decepcionará en parte después (7 a 9).

## Compruébalo sin mirar

1. ¿Por qué se barajan trozos y no días?
2. Con p = 0,05, ¿hay un 5 % de probabilidad de que la idea sea falsa?
3. ¿Por qué el mejor fondo de este año probablemente no lo sea el que viene, aunque su gestor sea bueno?

<details><summary>Respuestas</summary>

1. Para conservar las rachas de nervios del mercado real.
2. No. Depende también de cuántas ideas buenas haya entre las que pruebas.
3. Parte de su resultado fue suerte, y la suerte se sortea de nuevo.
</details>
