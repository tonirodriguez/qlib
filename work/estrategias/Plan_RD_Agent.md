# Plan de implantación de RD-Agent sobre el QLib del proyecto

| Campo | Valor |
|---|---|
| Fecha | 2026-12-25 (análisis en chat) · redactado el 2026-12-29 |
| Autor | QuantInvest Agent (para Toni Rodriguez) |
| Estado | **Propuesta — nada implantado.** Pendiente de decisión (§11). Runbook de instalación en [`../RunBook_RD-Agent.md`](../RunBook_RD-Agent.md) |
| Ámbito | `qlib/` — usar RD-Agent(Q) de Microsoft contra los datos y el QLib de este proyecto |
| Código del repo relacionado | `work/estrategias/*`, `workflow_baseline_lightgbm_alpha158_sp500_us.yaml`, `workflow_baseline_lightgbm_alpha158_stoxx600_eu.yaml` |
| Fuente analizada | `github.com/microsoft/RD-Agent` (`main`, leído el 2026-12-25) |

---

## 0. Resumen

- **RD-Agent** (Microsoft, MIT) es un loop de agentes LLM que **propone hipótesis, las convierte en código,
  las ejecuta y aprende del resultado**. En su escenario cuantitativo (RD-Agent(Q)) todo el paso final es
  **tu propio `qrun`**, no una librería nueva.
- El **enganche con tu QLib ya existe**: RD-Agent ejecuta `qrun conf.yaml` en un *workspace*, lee los
  resultados de mlflow con `read_exp_res.py` y puntúa con tres métricas que **tus runs ya escriben**
  (`IC`, `1day.excess_return_with_cost.annualized_return`, `...max_drawdown`).
- Lo que hay que adaptar: las plantillas (por defecto `cn_data` / `csi300` / `SH000300` y fechas
  2008-2016) a `us_data` / `sp500` / `^GSPC`, la descripción del escenario (si no, el LLM razona como si
  fuera el mercado chino) y el env de ejecución (`conda` clonando el tuyo, o Docker más adelante).
- **Plan**: F0 entorno + clave LLM · F1 integración mínima (plantilla US, `loop_n=1`) · F2 alinear con tu
  baseline · F3 piloto de 10-20 hipótesis con **holdout congelado** · F4 (opcional) EU / `fin_quant` ·
  F5 documentación. Docker después, con criterio de equivalencia.
- **Riesgo principal: data snooping a escala.** Un loop que busca factores y selecciona por IC sobre el
  tramo de validación es p-hacking automático; la gobernanza (§8) es obligatoria, no opcional.
- **Más allá de lo cuantitativo** (§12): el mismo loop aplica a modelos tabulares, series temporales,
  competiciones de ML, fine-tuning de LLM, RL, del paper al código y auditoría de datos; con la lista de
dónde **no** aplica y cómo arrancar un proyecto nuevo.

---

## 1. Qué es RD-Agent (y RD-Agent(Q))

- Repo: `microsoft/RD-Agent` — licencia MIT, ~15.900 estrellas, ~2.170 forks, último push 2026-12-10, Python.
  CLI `rdagent`.
- Idea: automatizar el ciclo I+D. Un agente **propone hipótesis** (LLM), un **coder** (CoSTEER) escribe el
  código con feedback iterativo y tests, un **runner** lo ejecuta en un *workspace*, y un **summarizer**
  genera el **feedback** (¿gana al SOTA?, ¿qué dirección probar después?), que alimenta la ronda siguiente.
  El ajuste por defecto es `evolving_n: 10` evoluciones, con `--step_n` y `--loop_n` para acotar.
- Entradas del escenario cuantitativo:
  - `rdagent fin_factor` — proponer/implementar **factores** nuevos (el principal).
  - `rdagent fin_model` — arquitecturas **PyTorch** de modelo.
  - `rdagent fin_quant` — co-optimización de factor + modelo.
  - `rdagent fin_factor_report --report-folder=<dir>` — leer **PDFs** (papers, informes) y convertirlos en factores.
  - `rdagent server_ui --port 19899` — UI web para ver trazas e **intervenir** (§7).
- Otros escenarios (misma maquinaria, no cuantitativos): `data_science` / `kaggle` (ML con validación
  automática, base de su resultado en MLE-bench), `llm_finetune` (SFT), `general_model`, `rl`.
- **Qué optimiza** (verificado en `rdagent/scenarios/qlib/developer/feedback.py`,
  `IMPORTANT_METRICS`): **`IC`**, **`1day.excess_return_with_cost.annualized_return`** y
  **`1day.excess_return_with_cost.max_drawdown`**. El feedback compara con el mejor (SOTA) y decide si
  sustituye.
- Nota de su propio prompt de feedback: *"cualquier mejora pequeña debe considerarse para entrar en el
  SOTA"*. Para tu caso eso habría que apretarlo (ver §8).

---

## 2. Cómo se conecta con QLib: el *seam*

RD-Agent **no importa QLib como librería**: lo lanza como **proceso externo**.

1. **Workspace**: copia una plantilla (Jinja) con `conf.yaml` + `read_exp_res.py` y los del experimento.
2. **Ejecución**: `qrun conf.yaml` en ese workspace (default_entry de `QlibCondaConf`), a través del
   entorno elegido.
3. **Lectura**: `python read_exp_res.py` en el mismo entorno: hace `qlib.init()`, coge el último recorder
   de mlflow (`R.list_recorders()`), vuelca sus métricas a `qlib_res.csv` y **carga
   `portfolio_analysis/report_normal_1day.pkl` para escribir `ret.parquet`**.
4. **Puntuación**: si `qlib_res.csv` existe, parsea el log y devuelve la serie de métricas al feedback.

**Consecuencias prácticas** (comprobadas):

- Si falta `PortAnaRecord`, `read_exp_res.py` falla al cargar `report_normal_1day.pkl` y el workspace
  devuelve *"No result file found"*; además `feedback.py` filtra `IMPORTANT_METRICS` con `.loc[...]` →
  `KeyError` si faltan. **Tu `workflow_baseline_lightgbm_alpha158_sp500_us.yaml` sí lo tiene** (tus
  `mlruns` de EE. UU. ya contienen esas tres claves). **El de STOXX 600 no** (solo `SignalRecord` +
  `SigAnaRecord`, la cartera se calcula en `evaluar_stoxx600.py`) → para EU habría que añadir
  `PortAnaRecord` o adaptar el scoring.
- Su `read_exp_res.py` hace **`qlib.init()` sin argumentos** → apunta a `cn_data` por defecto. Si en la
  máquina no existe `~/.qlib/qlib_data/cn_data`, esa línea hay que cambiarla a tu `us_data` (y el
  `TEST_FEATURE_CODE` de `rdagent/utils/qlib.py`, que valida expresiones con `SH600000` y el mismo
  `qlib.init()`).

### Entornos de ejecución

| Modo | Cómo | Detalle |
|---|---|---|
| `conda` (por defecto) | `QlibCondaEnv` | crea el env **`rdagent4qlib`** (Python 3.10) e instala `qlib` de `microsoft/qlib` **pinneado a `2fb9380b342556ddb50a4b24e4fe8655d548b2b8`**, más `catboost`, `xgboost`, `tables`, `torch`. **Solo lo crea si el env no existe** → con un env existente se lo salta y usa tu QLib. |
| `docker` | `QTDockerEnv` | imagen `local_qlib:latest` construida desde `rdagent/scenarios/qlib/docker/Dockerfile` (`FROM pytorch/pytorch:2.2.1-cuda12.1-cudnn8-runtime`, clona `microsoft/qlib` al mismo commit, `pip install -e .`, `catboost`, `xgboost`, `tables`). |

- Selector: **`MODEL_CoSTEER_ENV_TYPE=conda|docker`** (por defecto `conda`).
- Nombre del env: `QlibCondaConf.conda_env_name` (default `rdagent4qlib`) → al heredar de `EnvConf`
  (`BaseSettings` sin prefijo) se puede fijar con **`CONDA_ENV_NAME=<tu_env>`**; verificar en la práctica,
  y si no tira es una línea de patch.
- Volúmenes extra para Docker: `extra_volumes` (su Dockerfile usa `/root/.qlib`).

### La plantilla (lo que hay que adaptar)

`rdagent/scenarios/qlib/experiment/factor_template/conf_baseline.yaml` (+ `conf_combined_factors.yaml`,
`model_template/conf_baseline_factors_model.yaml`). Por defecto trae:

- `provider_uri: "~/.qlib/qlib_data/cn_data"`, `region: cn`, `market: csi300`, `benchmark: SH000300`
- `Alpha158DL` vía `NestedDataLoader`, con `{{ feature_expressions }}` y `{{ feature_names }}` (Jinja)
- `RobustZScoreNorm` + `Fillna` en features; `DropnaLabel` + **`CSZScoreNorm`** en la etiqueta
- `TopkDropoutStrategy` **topk 50 / n_drop 5**, `account: 100000000`, `limit_threshold: 0.095`,
  `open_cost 0.0005`, `close_cost 0.0015`, `min_cost 5`
- segmentos: train 2008-01-01 → 2014-12-31, valid 2015 → 2016, test desde 2017-01-01, `test_end: null`
- Fechas parametrizables por entorno: **`QLIB_FACTOR_*`**, `QLIB_MODEL_*`, `QLIB_QUANT_*`
  (`TRAIN_START`, `TRAIN_END`, `VALID_START`, `VALID_END`, `TEST_START`, `TEST_END`)

---

## 3. Estado de partida del proyecto y encaje

**Lo que ya tienes y sirve tal cual**

| Elemento | Por qué encaja |
|---|---|
| `~/.qlib/qlib_data/us_data` | misma estructura que espera QLib: features/calendars/instruments |
| `workflow_baseline_lightgbm_alpha158_sp500_us.yaml` | `qrun` directo; **incluye `PortAnaRecord`** → escribe las tres métricas que puntúa RD-Agent (verificado en `mlruns`) |
| universos PIT (`sp500`, `stoxx600_pit`) | evita que el agente optimice sobre un universo con sesgo de anticipación |
| `scripts/build_extra_universes.py`, `eu600_data`, `eu_etf_data` | universos extra para F4 |
| `scripts/run_us_cron.sh` + `check_us_cron.py` | actualización de datos, convive con el loop (no lanzar a la vez) |

**Gaps a cubrir**

| Gap | Qué hacer |
|---|---|
| Plantilla en `cn_data` / `csi300` / `SH000300` | plantilla US propia: `provider_uri: ~/.qlib/qlib_data/us_data`, `region: us`, `market: sp500`, `benchmark: ^GSPC` |
| Fechas por defecto 2008-2016 | `QLIB_FACTOR_TRAIN_START=2008-01-01`, `..._TRAIN_END=2018-12-31`, `..._VALID_START=2019-01-01`, `..._VALID_END=2021-12-31`, `..._TEST_START=2022-01-01`, `..._TEST_END=2026-12-09` (no dejes `test_end: null`: tu calendario acaba el 2026-12-16 y `end_time` = última fecha provoca el `IndexError` ya documentado en tu config) |
| `learn_processors`: plantilla `CSZScoreNorm`, tu baseline `CSRankNorm` | alinear (si no, el IC del agente no es comparable con tu referencia) |
| Cartera: plantilla topk 50 / n_drop 5 | `topk 30 / n_drop 3`, `account 100000`, `open_cost 0.0005`, `close_cost 0.0015`, `min_cost 5`, `limit_threshold 0.095` (como tu yaml) |
| `VWAP0` vacío (tu `us_data` no tiene `$vwap`, 1 de 158 features) | quitarlo de `feature_names` para que el agente no "optimice" una columna rellena de ceros |
| Descripción del escenario en chino | reescribir `QlibFactorScenario.get_scenario_all_desc()` / `experiment_setting` (`rdagent/scenarios/qlib/experiment/factor_experiment.py`) a S&P 500 / US; si no, las hipótesis vienen sesgadas a CSI300 |
| `read_exp_res.py` con `qlib.init()` por defecto (`cn_data`) | cambiar a `qlib.init(provider_uri=..., region=...)` o tener `cn_data` presente |
| EU (STOXX 600) sin `PortAnaRecord` | F4: añadirle `PortAnaRecord` (o un record propio que loguee las mismas claves) |
| Python | RD-Agent está **probado en 3.10 y 3.11** (CI y `constraints/*.txt` solo para esas dos; `requires-python >=3.10`; README: "3.10 and 3.11 are well-tested"). Tu env `qlib` es 3.10 → agente en **3.11** y ejecución en **3.10 no da problema**: RD-Agent **no importa qlib en su proceso** (el único `import qlib` está dentro de una cadena de código que se ejecuta en el entorno de qlib). Evita 3.12. |
| Memoria | en la máquina potente no es problema; en esta (7 GB) el `sp500` completo murió por OOM (§3 del Plan de Jubilación) → para pruebas aquí, subuniversos (`sp80_smoke`, `sp150_smoke`) |

---

## 4. Opciones de arquitectura

| Opción | Entorno | Pros | Contras |
|---|---|---|---|
| **A (recomendada para empezar)** | Agente en `conda` (3.11) + ejecución con **tu env `qlib` clonado** (`qlib_rd`, 3.10), `CONDA_ENV_NAME=qlib_rd` | rápido, sin Docker, usa tu fork y tus datos, se depura en directo | dos envs que mantener; el clon hay que refrescarlo si cambias dependencias |
| B | Docker (`local_qlib:latest` o imagen propia con tu fork) | aislamiento y reproducibilidad; GPU para modelos torch | imagen ~10 GB; dentro va qlib upstream pinneado, no tu fork (salvo que la construyas); más lento de iterar |
| C (default de RD-Agent) | que cree `rdagent4qlib` | cero fricción | duplica qlib (upstream pinneado, sin tus parches); descarga torch/catboost/xgboost |

**Recomendación**: **A ahora** (F0–F3), **B después** con criterio de equivalencia (§10). Antes de nada:
`conda env export -n qlib > qlib_env_backup.yml`.

---

## 5. Plan por fases

| Fase | Qué | Criterio de salida |
|---|---|---|
| **F0** | `conda create -n rdagent python=3.11` + `pip install rdagent`; `.env` con OpenRouter; `openclaw`/`rdagent --help`; una llamada real al modelo y otra al de embeddings | `rdagent --help` OK y las dos llamadas responden |
| **F1** | Integración mínima: `conda create -n qlib_rd --clone qlib`; `CONDA_ENV_NAME=qlib_rd`; `MODEL_CoSTEER_ENV_TYPE=conda`; plantilla US adaptada (§3); `rdagent fin_factor` con `loop_n=1` sobre **`sp80_smoke`** (o `sp150_smoke`) | workspace con `conf.yaml`, `qlib_res.csv`, `ret.parquet` y métricas en mlflow leídas por `read_exp_res.py` |
| **F2** | Alineación con tu baseline: misma config que `sp500` + comparación IC del agente vs tu LightGBM Alpha158 (referencias: smoke 80 tickers IC ≈ −0,0023; §3.1 del Plan de Jubilación) | comparativa con la misma métrica y las mismas fechas |
| **F3** | Piloto acotado: 10-20 hipótesis **pre-registradas**, holdout congelado, walk-forward por años, contador de intentos y corrección por múltiples pruebas | informe con nº de intentos, IC medio, deflated Sharpe y decisión |
| **F4** (opcional) | EU STOXX 600 (con `PortAnaRecord`) y/o `fin_quant` (factor + modelo) | el mismo tipo de informe en EU |
| **F5** | Documentación y runbook (sección en `Universos_Qlib.md` o en `work/estrategias/`) | comandos reproducibles y decisión escrita |

**Esto se hace en tu máquina potente** (no en este contenedor: sin Docker, sin claves, 4 GB libres).
Con máquina de sobra: `sp500` completo, `Alpha360` (360 features) y varios loops en paralelo
(`get_max_parallel`) son viables; el cuello de botella pasa a ser el coste de LLM.

---

## 6. Configuración LLM: OpenRouter

RD-Agent usa **LiteLLM** por defecto (`LiteLLMAPIBackend`). Con `.env` en la carpeta de trabajo:

```bash
# Chat (cualquier modelo de OpenRouter, con el prefijo openrouter/)
CHAT_MODEL=openrouter/anthropic/claude-sonnet-4.5
# Embeddings: OpenRouter SÍ los ofrece (ver abajo)
EMBEDDING_MODEL=openrouter/openai/text-embedding-3-small
OPENROUTER_API_KEY=sk-or-...

# Opcionales
ENABLE_RESPONSE_SCHEMA=False      # si el modelo no acepta json-schema
REASONING_THINK_RM=True           # si el modelo emite <think>...</think> y hay que limpiarlo
```

Notas verificadas el 2026-12-25:

- **OpenRouter sí tiene embeddings**: `POST https://openrouter.ai/api/v1/embeddings` (compatible OpenAI
  SDK) y `GET /api/v1/embeddings/models` → **43 modelos** (p. ej. `openai/text-embedding-3-small`,
  `openai/text-embedding-3-large`, `google/gemini-embedding-2`, `cohere/embed-5-pro`,
  `mistralai/mistral-embed-2312`, y **gratis** `nvidia/nemotron-3.5-embed-1b:free` y
  `nvidia/nemotron-3.5-embed-8b:free`, 32k de contexto). **Cuidado**: el `GET /api/v1/models` por defecto
  *excluye* los modelos de embeddings — hay que mirar `/api/v1/embeddings/models`.
- LiteLLM lo soporta con `openrouter/...` también para embeddings (su doc de OpenRouter: *"supports all
  the text / chat / vision / embedding models from OpenRouter"*,
  `embedding(model="openrouter/openai/text-embedding-3-small", input=[...])`).
- RD-Agent usa embeddings en el CoSTEER (`knowledge_management.py` →
  `calculate_embedding_distance_between_str_list`) para deduplicar conocimiento/factores, y en
  `pdf_loader.py`. Con uno de los gratis el coste de esa parte es 0.
- `completion_cost()` y `token_counter()` están envueltos en `try/except`: si LiteLLM no conoce el ID del
  modelo, avisa y sigue (coste NaN, tokens 0). No rompe.
- Alternativa sin OpenRouter: OpenAI, Azure, DeepSeek (`DEEPSEEK_API_KEY`), o embeddings locales con
  Ollama (`ollama/<modelo>`).
- `chat_model_map` permite modelos distintos por rol (barato para el coder, mejor para la hipótesis).

**Coste**: cada iteración son varias llamadas LLM + un `qrun`. Acotar con `loop_n`/`step_n` en F1 y F3.

---

## 7. Cómo se alimentan las hipótesis

Cuatro palancas (verificadas en el código):

1. **Interfaz humana con la Web UI** (`rdagent server_ui --port 19899`): hay *human-in-the-loop* real.
   - `_interact_init_params`: al arrancar te pide una **`user_instruction`** y el **conjunto de features**
     inicial, que valida ejecutándolas en el entorno de qlib (`validate_qlib_features`).
   - `_interact_hypo`: en cada ronda te manda la **hipótesis generada para editarla** antes de ejecutar.
   - `_interact_feedback`: deja también editar el **feedback**.
2. **Prompts del escenario** — `rdagent/scenarios/qlib/prompts.yaml`
   (`factor_hypothesis_specification`, `hypothesis_specification`): reglas tipo "1-5 factores por
   generación", "empezar por simples", "no repetir los del SOTA". Es donde meter restricciones (datos
   disponibles, sin vwap, sin look-ahead, ventanas) y tu lista prioritaria.
   - Además la generación se realimenta con `trace.hist` (hipótesis + feedback + métricas) y el SOTA; las
     **primeras 15 rondas** insiste en factores "fáciles y rápidos" y luego pide IC alto.
3. **Documentos**: `rdagent fin_factor_report --report-folder=<carpeta>` → `pdf_loader.py` recorre los
   `*.pdf` y extrae factores como `FactorTask`. Tienes `papers/` con PDFs.
4. **Tu biblioteca base**: `--base-features-path <dir>` con `base_factors.json` (`feature_name ->
   expresión`) y ficheros `.py`; el agente arranca con eso en `plan["feature_codes"]` y se le instruye a
   no duplicar. Es decir: **pasarle tu Alpha158 como conocimiento previo**. `--path` sirve para reanudar
   una sesión desde un checkpoint.

Ejemplo de hipótesis (para F3, pre-registrada):

> **Momentum del retorno nocturno** — "Las acciones cuyo retorno cierre→apertura ha sido persistente y
> positivo en las últimas 20 sesiones siguen superando en las 20 siguientes, porque la negociación
> informada se concentra en la sesión overnight" (Lou, Polk & Skouras 2018). Factor:
> `Mean($open/Ref($close,1)-1, 20)`. Signo esperado positivo; horizonte 20 sesiones; universo `sp500` PIT.

Qué devolvería el loop: JSON de factores (descripción, formulación LaTeX, variables) → `factor.py` con la
expresión → `qrun conf.yaml` → métricas (`IC`, `Rank IC`, `...max_drawdown`, …) → feedback con `decision`,
`observations`, `hypothesis_evaluation`, `new_hypothesis`.

---

## 8. Gobernanza anti data-snooping (obligatoria)

Un loop que prueba hipótesis y selecciona por IC sobre el mismo tramo es **data snooping a velocidad de
máquina**. Reglas mínimas antes de la primera ejecución de F3:

- **Holdout congelado**: p. ej. 2024-01-01 → 2026-12-09 que el loop **no vea** (el test del agente termina
  el 2023-12-31; el holdout se evalúa a mano una sola vez al final).
- **Walk-forward por años** (como `work/estrategias/` o `walkforward_stoxx600.py`); nada de usar el mismo
  tramo para elegir y evaluar.
- **Contador de intentos** explícito: `evolving_n`/`loop_n` acotados y registro del nº de hipótesis
  probadas (RD-Agent guarda la traza por sesión).
- **Corrección por múltiples pruebas**: deflated Sharpe o Benjamini-Hochberg sobre el IC incremental.
- **Criterio de éxito pre-registrado**: mejora de IC medio y del exceso anualizado con costes ≥ X sin
  empeorar el drawdown, y una única pasada final en holdout.
- **Validación por semillas** (con máquina potente) y CPCV/folds por años.
- Ojo con la lógica de su prompt: "cualquier mejora pequeña entra en el SOTA" → cambiarla en
  `feedback.py`/`prompts.yaml` por un umbral con significación.

---

## 9. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Data snooping (el principal) | §8, holdout congelado y contador de intentos |
| Ensuciar el env `qlib` | backup (`conda env export`) + clon `qlib_rd` |
| Plantilla y prompt en chino (`cn_data`/`csi300`) | reescribir plantilla y descripción del escenario (`factor_experiment.py`) |
| `read_exp_res.py` necesita `PortAnaRecord` y llama `qlib.init()` (cn_data) | usar la config US que ya lo tiene; apuntar el `init()` a `us_data` |
| Coste de LLM desbocado | `loop_n=1`, `step_n`, modelo barato para cribar, `chat_model_map` |
| Memoria (si se prueba en la máquina pequeña) | subuniversos `sp80_smoke`/`sp150_smoke`; baseline completa solo en la potente |
| Yahoo 429 / cron US a la vez | RD-Agent usa tus datos (no baja precios); no lanzar cron y loop a la vez |
| Reproducibilidad | semillas fijas, `pip freeze` del env del agente, plantilla versionada en el repo |

---

## 10. Paso a Docker (cuando F1–F3 estén validados)

1. Imagen: la `local_qlib:latest` de su Dockerfile **o una tuya** con tu fork de qlib (`pip install -e .`).
2. Montar `~/.qlib` dentro (su Dockerfile usa `/root/.qlib`; `extra_volumes`).
3. Mismo `.env`; `MODEL_CoSTEER_ENV_TYPE=docker`.
4. GPU con `--gpus all` si quieres modelos torch (la imagen base es CUDA 12.1).
5. **Criterio de equivalencia**: repetir el mismo run de F2 en Docker, misma semilla, y comparar IC y
   métricas con el run en conda. Si coinciden, migración validada.
6. Fijar la versión de `rdagent` (`pip freeze`) dentro de la imagen; plantilla versionada en el repo para
   que ambos caminos usen la misma.

---

## 11. TODO

- [x] **Plantillas US preparadas** en `work/estrategias/rd_agent/`: `conf_baseline_us.yaml`, `conf_combined_factors_us.yaml`, `read_exp_res_us.py`, `generate_data_us.py`, `instalar_en_rdagent.py` (copia al paquete, backup `.orig`, `--restore`), `base_factors.json` (9 factores de momentum), `momentum_hipotesis.md`, `README.md`. RD-Agent instalado y validado aquí en `~/.venvs/rdagent` (Python 3.11.18, `rdagent --help` OK, 1,7 GB). Las 9 expresiones se han ejecutado en `us_data` sin error (2026-12-29).
- [ ] Decidir máquina y si el agente va en `conda` 3.11 + `qlib_rd` (opción A) o en Docker (B).
- [ ] F0: `conda create -n rdagent python=3.11`, `pip install rdagent`, `.env` con OpenRouter (chat + embeddings), prueba de una llamada de cada tipo.
- [ ] F1: clonar env (`conda create -n qlib_rd --clone qlib`), `CONDA_ENV_NAME=qlib_rd`, plantilla US adaptada y `loop_n=1` sobre `sp80_smoke`.
- [x] `read_exp_res.py` y `TEST_FEATURE_CODE` ajustados a `us_data` por el instalador (`instalar_en_rdagent.py`); ya no depende de `cn_data`.
- [ ] Escribir los `QLIB_FACTOR_*` de fechas en el `.env` (test_end 2026-12-09, no null).
- [ ] Quitar `VWAP0` de `feature_names` (o documentarlo como vacío).
- [ ] F2: comparar IC del agente con la baseline (`sp500`) en las mismas fechas.
- [ ] F3: piloto pre-registrado (10-20 hipótesis), holdout congelado, walk-forward, contador y corrección.
- [ ] F4 (opcional): añadir `PortAnaRecord` al workflow de STOXX 600 y probar `fin_quant`.
- [ ] Docker después (§10) con criterio de equivalencia.

**Decisiones que necesito de ti**: máquina/GPU y Docker; modelo de chat y de embeddings en OpenRouter
(o el gratuito `nvidia/nemotron-3.5-embed-1b:free`); si el piloto va sobre `sp500` o sobre un subconjunto;
y la fecha del holdout congelado.

---

## 12. Proyectos a los que aplicar RD-Agent

### 12.1 La pregunta previa: ¿el ciclo se cierra solo?

RD-Agent sirve cuando se cumplen **cuatro condiciones**:

1. **Métrica objetiva y automática** (un número que el loop pueda leer sin juicio humano).
2. **El experimento es código** que el agente puede reescribir (features, arquitectura, pipeline).
3. **Cada prueba es barata** en tiempo y dinero (muchas iteraciones).
4. **Datos con verdad** contra la que medir (etiquetas, precios futuros, benchmark).

Con eso, el ciclo *propone hipótesis → escribe código → ejecuta → hace feedback* funciona. Si falla alguna, el loop se atasca
(o, peor, optimiza ruido).

### 12.2 Lo que trae de serie

| Escenario | Comando / módulo | Para qué |
|---|---|---|
| **Quant** | `fin_factor`, `fin_model`, `fin_quant`, `fin_factor_report` (`scenarios/qlib`) | minería de factores, arquitecturas PyTorch, co-optimización, factores desde PDF |
| **Data science / Kaggle** | `rdagent data_science --competition <nombre>` (`scenarios/data_science`, `scenarios/kaggle`) | ML con validación automática; su banco de pruebas es **MLE-bench** (75 competiciones de Kaggle) |
| **Fine-tuning de LLM** | `llm_finetune` (`scenarios/finetune`) | FT-Agent: generar datasets y recetas de ajuste fino (artículo aceptado en ICML 2026) |
| **General model** | `general_model` (`scenarios/general_model`) | arquitecturas para **series temporales fuera de QLib** (demanda, energía, sensores) |
| **RL** | escenario `rl` (`autorl_bench`) | entrenamiento y ajuste de agentes de decisión |
| **Transversales** | `server_ui`, `grade_summary`, `health_check` | human-in-the-loop (§7), resúmenes, diagnóstico |

### 12.3 Proyectos a los que sí

1. **Modelos sobre datos tabulares**: riesgo de crédito, churn, fraude, triaje, mantenimiento predictivo — búsqueda automática de features y arquitectura con una métrica fijada por ti.
2. **Series temporales**: forecast de demanda, precio, carga; variante `general_model`.
3. **Tu ámbito cuant**: factores, modelos y evaluación por IC/Sharpe (este documento).
4. **Benchmarks y competiciones de ML**: kaggle/MLE-bench o un benchmark interno propio (comparar agentes, autoevaluación).
5. **Fine-tuning de LLM**: adaptación a un dominio, generación de datos de SFT.
6. **Del paper al código**: el patrón de `fin_factor_report` (PDF → hipótesis → implementación → prueba) se generaliza a papers de cualquier área; tienes `papers/` como ejemplo de insumos.
7. **RL / control**: cuando el entorno es simulable y la recompensa automática.
8. **Data-centric**: auditoría de datos y etiquetas, generación de features desde informes (I+D sobre los datos, no solo sobre el modelo).

**Ideas concretas para tu perfil (seguridad técnica de IA)**: reproducir automáticamente métodos de papers de
seguridad (ataques y defensas) contra un benchmark; búsqueda de modelos/features para detección (malware,
phishing, abuso); generación de datos sintéticos y curación de datos para ajuste de LLM; auditorías de datos de
entrenamiento. En todos, con el mismo criterio que en quant: la métrica puede ser un benchmark, pero el
objetivo de seguridad necesita umbrales y revisión humana.

### 12.4 Proyectos dónde no aplicar (o aplica mal)

- **Evaluación cualitativa** (redacción, relevancia subjetiva): el loop necesita número.
- **Experimentos caros o lentos** (horas por intento, hardware escaso): caen las iteraciones y no compensa.
- **Datos muy pequeños o sin señal**: el agente “optimiza” ruido.
- **Tareas con riesgo ético o legal** (y todo lo que ejecute código sin sandbox): el agente puede proponer, la decisión es humana.
- **Cuando la búsqueda ve el test**: el mismo **data snooping** de §8 — IC alto en una búsqueda de 200 intentos vale mucho menos.

### 12.5 Cómo arrancar un proyecto nuevo (uno que no sea de serie)

1. **Fijar métrica y holdout congelado** antes de nada.
2. **Empaquetar el experimento** como script reproducible (o `qrun`-equivalente) con su *workspace* y su entorno.
3. **Escribir un `Scenario`** (descripción del problema, interfaz del experimento, formato de salida) — es lo que hace que el LLM proponga cosas sensatas; si se copia el escenario de otro dominio, las hipótesis salen sesgadas (como pasó con `cn_data`/`csi300` en §3).
4. **Definir el espacio de hipótesis y el presupuesto** (`loop_n`, `step_n`, modelo de chat y de embeddings).
5. **Registrar intentos y resultados** (como tus `mlruns`) y corregir por múltiples pruebas.
6. **Sandbox**: el agente escribe y ejecuta código; Docker o un entorno aislado (§10), nunca tu entorno de producción.

### 12.6 La analogía útil

RD-Agent es un “científico junior infinito” al que hay que **dirigir con pre-registro**: le das la pregunta y la
lista de ideas (human-in-the-loop o `user_instruction`, §7) y él implementa y mide rápido. Si se le deja buscar
libremente sobre tus datos te dará un IC de 0,05 y un modelo que no vuelve a funcionar fuera de la muestra.

---

## 13. Evidencia verificada (2026-12-25, repo `microsoft/RD-Agent` @ `main`)

- GitHub API: MIT, 15.920 estrellas, 2.167 forks, push 2026-12-10, `default_branch: main`.
- `pyproject.toml`: `requires-python >=3.10`, classifiers 3.10 y 3.11; `dependencies` desde
  `requirements.txt`; CI (`.github/workflows/ci.yml`) con matriz `3.10`, `3.11`; `constraints/3.10.txt` y
  `3.11.txt` (sin 3.12).
- `rdagent/oai/backend/litellm.py`: `completion(...)`, `embedding(model=...)`; `completion_cost` y
  `token_counter` en `try/except`; `supports_response_schema` condicionado a `enable_response_schema`.
- `rdagent/oai/llm_conf.py`: `chat_model`, `embedding_model`, `enable_response_schema`,
  `reasoning_think_rm`, `chat_model_map`; settings por variables de entorno con el nombre del campo.
- `rdagent/utils/env.py`: `QlibCondaConf.conda_env_name = "rdagent4qlib"`, `default_entry = "qrun conf.yaml"`;
  `QlibCondaEnv.prepare()` crea el env con `microsoft/qlib@2fb9380b…` solo si no existe;
  `QTDockerEnv` con imagen `local_qlib:latest`.
- `rdagent/scenarios/qlib/experiment/factor_template/conf_baseline.yaml`: `cn_data`, `cn`, `csi300`,
  `SH000300`, `CSZScoreNorm`, topk 50/n_drop 5, account 100000000, segmentos 2008→2014/2015-2016/2017+.
- `rdagent/scenarios/qlib/experiment/factor_template/read_exp_res.py`: `metrics =
  latest_recorder.list_metrics()` → `qlib_res.csv`; `load_object("portfolio_analysis/report_normal_1day.pkl")`
  → `ret.parquet`.
- `rdagent/scenarios/qlib/developer/feedback.py`: `IMPORTANT_METRICS = ["IC",
  "1day.excess_return_with_cost.annualized_return", "1day.excess_return_with_cost.max_drawdown"]`.
- `rdagent/components/workflow/rd_loop.py`: `_interact_init_params`, `_interact_hypo`, `_interact_feedback`,
  `_init_base_features` (`base_factors.json` + `.py`, validación con `validate_qlib_features`).
- `rdagent/app/qlib_rd_loop/conf.py`: `QLIB_MODEL_*`, `QLIB_FACTOR_*`, `QLIB_QUANT_*`, `evolving_n: 10`.
- `rdagent/utils/qlib.py`: `TEST_FEATURE_CODE` con `import qlib` y `D.features(["SH600000"], ...)`
  (único `import qlib` del agente; se ejecuta en el env de qlib).
- OpenRouter: `GET /api/v1/embeddings/models` → 43 modelos (incl. gratis); `GET /api/v1/models` (489) los
  excluye; `POST /api/v1/embeddings` existe (401 sin clave). LiteLLM doc: soporta embedding con
  `openrouter/...`.
- Tus datos: `mlruns` de la baseline US contienen `IC`, `1day.excess_return_with_cost.annualized_return`,
  `1day.excess_return_with_cost.max_drawdown`; `~/.qlib/qlib_data/us_data/features/aapl/` no tiene
  `vwap.day.bin`; el workflow de STOXX 600 no incluye `PortAnaRecord`.

---

*Documento de propuesta. Ninguna instalación se ha hecho en esta máquina (sin Docker, sin claves LLM,
4 GB de RAM libres). Cualquier cambio del entorno de inversión pasa por un asesor financiero y, para la
parte fiscal, por un asesor fiscal.*