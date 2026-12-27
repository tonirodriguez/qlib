# Nivel 6: escribir la pregunta antes de ver la respuesta

Un tirador dispara a un granero y después pinta la diana alrededor del agujero. Siempre acierta. **Prerregistrar es pintar la diana antes de disparar.**

| Fichero | Qué es |
|---|---|
| `hipotesis/PLANTILLA.md` | La plantilla, para copiarla en cada idea |
| `hipotesis/001_cambio_de_mes.md` | Un ejemplo completo, con su resultado |
| `hipotesis/registro.md` | La lista de todo lo que se ha probado |
| `hipotesis_001.py` | El experimento. Se niega a ejecutarse dos veces |

## Los siete pasos

1. **Predicción** que pueda salir falsa. «El momentum es interesante» no vale. «Sube más de X» sí.
2. **Por qué.** Alguien pierde lo que tú ganas. ¿Quién, y por qué lo consiente?
3. **¿Puede contestar?** Si con tus datos solo se detecta un efecto mayor que el que esperas, para (Nivel 2).
4. **Dos números:** con cuál la adoptas y con cuál la abandonas.
5. **Guarda el plan en git** antes de ejecutar. Su fecha es tu testigo.
6. **Ejecuta una vez.**
7. **Escribe el resultado**, sea cual sea, y apúntalo en el registro.

## El ejemplo: la bolsa y el cambio de mes

Un artículo de 2008 encontró que, entre 1926 y 2005, casi toda la subida de la bolsa de Estados Unidos ocurría en cuatro días: el último de cada mes y los tres primeros del siguiente. ¿Sigue pasando?

**Por qué es una buena pregunta para practicar**
- Se prueba con datos **posteriores a 2005**, que los autores no pudieron ver.
- Hay 250 cambios de mes que no se solapan.
- Antes de ejecutar se calculó que el experimento **sí podía contestar**: detectaba una diferencia de 0,12 puntos al día, y la publicada es de 0,15.

**Qué salió**

| | Anunciado | Resultado |
|---|---:|---:|
| Diferencia por día | 0,15 puntos | **0,01 puntos** |
| Intervalo del 95 % | por encima de 0 | de −0,06 a 0,08 |
| Sharpe estando solo esos días | mejor que siempre invertido | 0,16 frente a 0,56 |

**Veredicto: abandono.** El intervalo queda entero por debajo de 0,15, que era el criterio escrito.

Compáralo con tu momentum a 120 días (Nivel 2). Los dos son «no he encontrado nada», pero no significan lo mismo:

- **Momentum:** el experimento no podía contestar. No sabes nada nuevo.
- **Cambio de mes:** podía contestar, y dijo que el efecto publicado no aparece en estos 21 años. **Eso es conocimiento.**

## La tentación

Al ver ese resultado apetece probar con cinco días, con el Nasdaq o solo desde 2015. Alguna variante saldría bien: con 20 intentos, hay un 64 % de probabilidades de que una lo parezca (Nivel 3). Por eso el plan decía «una variante, y no más».

Si de verdad crees en otra versión, es **otra hipótesis**: número 002, con su propio plan y **otros datos** que no hayas visto.

## Desviaciones: también se cuentan

El plan decía «hasta el último mes completo». La diferencia lo cumple, pero los dos Sharpes llegan hasta el 24 de diciembre. No cambia el veredicto y está apuntado en el resultado. Nadie sigue un plan a la perfección. Lo honesto es decir en qué te has salido.

## Lo que este nivel no resuelve

- **Lo que ya sabías.** Si has visto el gráfico, prerregistrar después no sirve. Por eso la plantilla pregunta qué has visto ya.
- **Una pregunta mala.** El protocolo hace honesta la respuesta, no interesante la pregunta.
