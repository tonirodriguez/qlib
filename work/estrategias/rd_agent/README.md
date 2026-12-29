# RD-Agent con los datos de QLib del proyecto (`us_data`)

Piezas para lanzar **RD-Agent(Q)** sobre `~/.qlib/qlib_data/us_data` (S&P 500). Contexto y plan
completo en [`../Plan_RD_Agent.md`](../Plan_RD_Agent.md); guía de instalación paso a paso en
[`../../RunBook_RD-Agent.md`](../../RunBook_RD-Agent.md); hipótesis de momentum en
[`momentum_hipotesis.md`](momentum_hipotesis.md).

## Ficheros

| Fichero | Qué es |
|---|---|
| `conf_baseline_us.yaml` | Plantilla US del experimento base (Jinja): `us_data` / `us` / `sp500` / `^GSPC`, etiqueta a 20 sesiones, `CSRankNorm`, topk 30 / n_drop 3, cuenta 100.000, costes 5/15 pb, `test_end` 2026-12-09 |
| `conf_combined_factors_us.yaml` | La misma para el experimento con factores combinados (SOTA + nuevos) |
| `read_exp_res_us.py` | `read_exp_res.py` con `qlib.init(provider_uri="~/.qlib/qlib_data/us_data", region="us")` |
| `generate_data_us.py` | Genera `daily_pv_all.h5` / `daily_pv_debug.h5` (el h5 que usa el coder de factores) con `sp500_liquid` |
| `instalar_en_rdagent.py` | Copia lo anterior al paquete `rdagent` instalado (con backups `.orig`), cambia `CSI300`→`S&P 500` en `prompts.yaml` y parchea `rdagent/utils/qlib.py` (validación de features: `qlib.init()`→us_data, `SH600000`→`AAPL`). Tiene `--dry-run` y `--restore` |
| `base_features/base_factors.json` | Librería base de momentum (`nombre -> expresión`), para `--base-features-path work/estrategias/rd_agent/base_features`. Va en subcarpeta porque RD-Agent carga **todos los `*.py`** de la carpeta como código de factores (y aquí hay scripts) |
| `momentum_hipotesis.md` | Hipótesis pre-registradas, protocolo y criterios de éxito |

Las plantillas se han validado aquí: renderizan con Jinja y parsean como YAML; las 9 expresiones de
`base_features/base_factors.json` se han ejecutado en `us_data` sin error (2026-12-29).

## Puesta en marcha (en la máquina potente)

### 0) Entornos

```bash
# agente (probado en 3.11; RD-Agent está testado en 3.10 y 3.11)
conda create -n rdagent python=3.11 -y && conda activate rdagent
pip install rdagent

# ejecución de qlib: clon de tu env actual (Python 3.10), para no tocar el de producción
conda create -n qlib_rd --clone qlib -y
```

> RD-Agent no importa qlib en su propio proceso: lo ejecuta en el entorno de `CONDA_ENV_NAME`.
> Por eso el agente puede ir en 3.11 y el env de qlib en 3.10.

### 1) `.env` (OpenRouter)

```bash
cat > .env <<'EOF'
CHAT_MODEL=openrouter/anthropic/claude-sonnet-4.5
EMBEDDING_MODEL=openrouter/openai/text-embedding-3-small
OPENROUTER_API_KEY=sk-or-...
# opcionales
ENABLE_RESPONSE_SCHEMA=False
REASONING_THINK_RM=True
EOF
```

Alternativa de embeddings a coste 0: `EMBEDDING_MODEL=openrouter/nvidia/nemotron-3.5-embed-1b:free`.

### 2) Instalar las plantillas en el paquete

```bash
python work/estrategias/rd_agent/instalar_en_rdagent.py --dry-run   # ver qué hará
python work/estrategias/rd_agent/instalar_en_rdagent.py             # hacerlo
python work/estrategias/rd_agent/instalar_en_rdagent.py --restore   # deshacer
```

### 3) Variables de entorno del loop

```bash
export CONDA_ENV_NAME=qlib_rd          # env donde se ejecuta qrun (el clon de tu qlib)
export MODEL_CoSTEER_ENV_TYPE=conda    # conda (por defecto) o docker
# fechas (opcionales; estos son los valores por defecto de las plantillas)
export QLIB_FACTOR_TRAIN_START=2008-01-01 QLIB_FACTOR_TRAIN_END=2018-12-31
export QLIB_FACTOR_VALID_START=2019-01-01 QLIB_FACTOR_VALID_END=2021-12-31
export QLIB_FACTOR_TEST_START=2022-01-01  QLIB_FACTOR_TEST_END=2026-12-09
```

### 4) Datos del coder de factores (`daily_pv.h5`)

El coder necesita un h5 de muestra. `generate_data_folder_from_qlib()` lo hace con `QTDockerEnv`
(**necesita Docker**). Sin Docker, a mano:

```bash
mkdir -p /tmp/rdagent_data && cd /tmp/rdagent_data
~/anaconda3/envs/qlib/bin/python /opt/src/qlib/work/estrategias/rd_agent/generate_data_us.py

# RD-Agent lo espera en (relativo al cwd desde donde lanzas rdagent):
#   git_ignore_folder/factor_implementation_source_data/daily_pv.h5
#   git_ignore_folder/factor_implementation_source_data_debug/daily_pv.h5
mkdir -p git_ignore_folder/factor_implementation_source_data git_ignore_folder/factor_implementation_source_data_debug
cp daily_pv_all.h5   git_ignore_folder/factor_implementation_source_data/daily_pv.h5
cp daily_pv_debug.h5 git_ignore_folder/factor_implementation_source_data_debug/daily_pv.h5
# y el README del paquete en las dos carpetas (lo usa get_data_folder_intro):
cp "$(python -c 'import rdagent, pathlib; print(pathlib.Path(rdagent.__file__).parent)')/scenarios/qlib/experiment/factor_data_template/README.md" \
   git_ignore_folder/factor_implementation_source_data/README.md
```

(Alternativa: `FACTOR_CoSTEER_DATA_FOLDER` / `FACTOR_CoSTEER_DATA_FOLDER_DEBUG` para apuntar a otras rutas.)

### 5) Lanzar

```bash
# 1 vuelta, con la librería base de momentum como conocimiento previo
python -m rdagent.app.qlib_rd_loop.factor --loop_n 1 \
  --base-features-path work/estrategias/rd_agent/base_features
```

> El CLI `rdagent fin_factor` de esta versión no expone `--base-features-path`; por eso se llama al
> módulo directamente (usa `fire`).

### Qué mirar

- `git_ignore_folder/RD-Agent_workspace/` — el *workspace* de cada ronda: `conf.yaml`, `qlib_res.csv`,
  `ret.parquet`.
- `rdagent` deja trazas en `log/` (o `--log`), y `rdagent server_ui --port 19899` para verlas e intervenir.
- El feedback puntúa con `IC`, `1day.excess_return_with_cost.annualized_return` y
  `1day.excess_return_with_cost.max_drawdown` (los tres salen de `PortAnaRecord`, presente en nuestras
  plantillas).

## Avisos

- `test_end` **no** puede quedar en `null`: el calendario de `us_data` acaba el 2026-12-16 y qlib necesita
  un paso más de calendario (si no, `IndexError`). Si actualizas los datos, mueve `QLIB_FACTOR_TEST_END`.
- La etiqueta es a 20 sesiones → los IC diarios se solapan ~20× y el ICIR de `SigAnaRecord` sale inflado.
  El t honesto se calcula con un IC cada 20 sesiones (como en `evaluar_stoxx600.py`).
- `us_data` en esta máquina llega al 2026-12-16; en la de Toni, al 2026-12-24.
- Nada de esto es asesoramiento financiero; y el loop **no** debe ver el holdout congelado
  (`momentum_hipotesis.md` §3).
