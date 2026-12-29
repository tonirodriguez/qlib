# RunBook — instalar RD-Agent en otra máquina y usarlo con `us_data`

| Campo | Valor |
|---|---|
| Fecha | 2026-12-29 |
| Objetivo | Instalar **RD-Agent(Q)** en una máquina distinta (Ubuntu/WSL con conda) y dejarlo funcionando contra el `qlib` y los datos del proyecto |
| Máquina destino | Ubuntu o WSL, con `conda`, repo en `/opt/src/qlib`, env `qlib` (Python 3.10) y `~/.qlib/qlib_data/us_data` |
| Ficheros del repo | `work/estrategias/rd_agent/` (plantillas, instalador, `base_features/`, `momentum_hipotesis.md`, `README.md`) |
| Contexto | [`work/estrategias/Plan_RD_Agent.md`](work/estrategias/Plan_RD_Agent.md) |
| Nota | En el contenedor de análisis **no** queda instalado (se borró el venv de prueba) |

---

## 0. Requisitos

- `conda` (o mamba) en el `PATH` del shell desde el que se lanza (RD-Agent llama a `conda run`).
- ~5 GB de disco libres, internet.
- Repo `qlib` actualizado (contiene `work/estrategias/rd_agent/`).
- Env `qlib` con `~/.qlib/qlib_data/us_data` (dataset de EE. UU.).
- Clave de **OpenRouter** para chat y embeddings.

## 1. Entorno del agente (Python 3.11)

RD-Agent está probado en 3.10 y 3.11 (CI y `constraints/`). El agente puede ir en 3.11 aunque el env de
qlib sea 3.10: **RD-Agent no importa qlib en su proceso**, lo ejecuta en el otro entorno.

```bash
conda create -n rdagent python=3.11 -y
conda activate rdagent
pip install --upgrade pip
pip install rdagent
rdagent --help          # deben salir fin_factor, fin_model, fin_quant, fin_factor_report, ...
```

## 2. Repo actualizado

```bash
cd /opt/src/qlib && git pull
ls work/estrategias/rd_agent
# conf_baseline_us.yaml  conf_combined_factors_us.yaml  read_exp_res_us.py  generate_data_us.py
# instalar_en_rdagent.py  base_features/  momentum_hipotesis.md  README.md
```

## 3. Clon del env de qlib (no tocar el de producción)

```bash
conda create -n qlib_rd --clone qlib -y
conda run -n qlib_rd python -c "import qlib; print(qlib.__file__)"   # debe apuntar a /opt/src/qlib/qlib
```

## 4. `.env` en la carpeta desde la que se lanza (`/opt/src/qlib`)

```bash
cat > .env <<'EOF'
CHAT_MODEL=openrouter/anthropic/claude-sonnet-4.5
EMBEDDING_MODEL=openrouter/openai/text-embedding-3-small
OPENROUTER_API_KEY=sk-or-...
ENABLE_RESPONSE_SCHEMA=False
REASONING_THINK_RM=True
EOF
```

- El CLI `rdagent` carga el `.env` del directorio actual (`load_dotenv(".env")`). Si se llama al módulo
  directamente, usar `dotenv run --` (el venv trae el ejecutable `dotenv`) o exportar las variables.
- Alternativa de embeddings a coste 0: `EMBEDDING_MODEL=openrouter/nvidia/nemotron-3.5-embed-1b:free`.

## 5. Instalar las plantillas US en el paquete

Con el env `rdagent` activado:

```bash
python work/estrategias/rd_agent/instalar_en_rdagent.py --dry-run   # ver qué hará
python work/estrategias/rd_agent/instalar_en_rdagent.py             # hacerlo
```

Copia (con backups `.orig`): `conf_baseline.yaml`, `conf_combined_factors.yaml`, `read_exp_res.py`,
`factor_data_template/generate.py`; cambia `CSI300` → `S&P 500` en `scenarios/qlib/experiment/prompts.yaml`
y parchea `utils/qlib.py` (la validación de features usaba `qlib.init()`→`cn_data` y `SH600000` → ahora
`us_data` y `AAPL`). Se deshace con `--restore`.

## 6. Datos del coder de factores (`daily_pv.h5`)

**Con Docker** (es lo que hace RD-Agent por defecto):

```bash
python -c "from rdagent.scenarios.qlib.experiment.utils import generate_data_folder_from_qlib as g; g()"
```

**Sin Docker** (a mano):

```bash
mkdir -p /tmp/rdagent_data && cd /tmp/rdagent_data
~/anaconda3/envs/qlib/bin/python /opt/src/qlib/work/estrategias/rd_agent/generate_data_us.py

mkdir -p git_ignore_folder/factor_implementation_source_data git_ignore_folder/factor_implementation_source_data_debug
cp daily_pv_all.h5   git_ignore_folder/factor_implementation_source_data/daily_pv.h5
cp daily_pv_debug.h5 git_ignore_folder/factor_implementation_source_data_debug/daily_pv.h5

P=$(python -c "import rdagent,pathlib;print(pathlib.Path(rdagent.__file__).parent)")
cp "$P/scenarios/qlib/experiment/factor_data_template/README.md" git_ignore_folder/factor_implementation_source_data/README.md
cp "$P/scenarios/qlib/experiment/factor_data_template/README.md" git_ignore_folder/factor_implementation_source_data_debug/README.md
```

Las rutas `git_ignore_folder/...` son relativas al directorio desde el que se lanza `rdagent`; se pueden
cambiar con `FACTOR_CoSTEER_DATA_FOLDER` y `FACTOR_CoSTEER_DATA_FOLDER_DEBUG`.

## 7. Variables de entorno

```bash
export CONDA_ENV_NAME=qlib_rd          # se lee del entorno (comprobado: QlibCondaConf.conda_env_name)
export MODEL_CoSTEER_ENV_TYPE=conda    # conda (por defecto) o docker
export QLIB_FACTOR_TRAIN_START=2008-01-01 QLIB_FACTOR_TRAIN_END=2018-12-31
export QLIB_FACTOR_VALID_START=2019-01-01 QLIB_FACTOR_VALID_END=2021-12-31
export QLIB_FACTOR_TEST_START=2022-01-01  QLIB_FACTOR_TEST_END=2026-12-17
```

- `QLIB_FACTOR_TEST_END`: no puede ser `null` ni la última fecha del calendario de `us_data` (qlib necesita
  un paso más de calendario → `IndexError`). Con `us_data` al 2026-12-24, `2026-12-17` deja margen.
- Los mismos prefijos existen para `fin_model` (`QLIB_MODEL_*`) y `fin_quant` (`QLIB_QUANT_*`).

## 8. Primera vuelta (1 iteración), con la librería de momentum como base

```bash
cd /opt/src/qlib
dotenv run -- python -m rdagent.app.qlib_rd_loop.factor --loop_n 1 \
  --base-features-path work/estrategias/rd_agent/base_features
```

- `--base-features-path` apunta a **`base_features/`** (no a `rd_agent/`): RD-Agent carga *todos* los `*.py`
  de la carpeta como código de factores y ahí hay scripts. Dentro está `base_factors.json` (9 expresiones
  de momentum validadas en `us_data`).
- El CLI `rdagent fin_factor` de esta versión no expone `--base-features-path`; por eso se llama al módulo
  (`fire`).

## 9. Qué mirar

- `git_ignore_folder/RD-Agent_workspace/` — el *workspace* de cada ronda: `conf.yaml`, `qlib_res.csv`,
  `ret.parquet`.
- Trazas en `log/`; UI en `rdagent server_ui --port 19899` (human-in-the-loop: editar hipótesis y feedback).
- El feedback puntúa con `IC`, `1day.excess_return_with_cost.annualized_return` y
  `1day.excess_return_with_cost.max_drawdown` (salen de `PortAnaRecord`, presente en las plantillas).

## 10. Errores frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `conda: command not found` dentro del loop | conda no está en el `PATH` del shell | exportar conda en el `.bashrc` y relanzar |
| `IndexError` de calendario en `qrun` | `QLIB_FACTOR_TEST_END` demasiado tarde | bajar la fecha (≥ 1 semana antes del final del calendario) |
| `KeyError` en `feedback.py` (`IMPORTANT_METRICS`) | falta `PortAnaRecord` en el `conf.yaml` | usar las plantillas US (lo incluyen) |
| No encuentra el env de qlib | `CONDA_ENV_NAME` mal o env sin crear | `conda env list` y revisar la variable |
| OOM en `qrun` | `sp500` completo con poca RAM | reducir universo (`sp500_liquid` o un `instruments` propio) |
| `No result file found` | `read_exp_res.py` no encontró `report_normal_1day.pkl` | revisar el log del workspace; el `conf.yaml` debe tener `PortAnaRecord` |
| Validación de features falla (`cn_data`) | falta el parche de `utils/qlib.py` | volver a ejecutar `instalar_en_rdagent.py` |

## 11. Alternativa Docker

- Construir `local_qlib:latest` desde `rdagent/scenarios/qlib/docker/Dockerfile` (o una imagen propia con el
  fork de qlib del proyecto) y montar `~/.qlib` (su Dockerfile usa `/root/.qlib`).
- `export MODEL_CoSTEER_ENV_TYPE=docker`.
- Criterio de equivalencia: repetir la vuelta 1 en Docker y comparar IC y métricas con la de conda.

## 12. Deshacer

```bash
conda deactivate && conda env remove -n rdagent -y        # agente
conda env remove -n qlib_rd -y                            # clon de qlib (opcional)
python work/estrategias/rd_agent/instalar_en_rdagent.py --restore   # plantillas originales en site-packages
rm -rf git_ignore_folder/RD-Agent_workspace log           # artefactos del loop
```

## 13. Referencias

| Fichero | Qué es |
|---|---|
| `work/estrategias/Plan_RD_Agent.md` | Análisis de RD-Agent, encaje con el proyecto, plan F0–F5 y gobernanza |
| `work/estrategias/rd_agent/README.md` | Detalle de las plantillas US y del instalador |
| `work/estrategias/rd_agent/momentum_hipotesis.md` | Hipótesis de momentum pre-registradas y protocolo |
| `work/estrategias/rd_agent/base_features/base_factors.json` | Librería base (9 factores) para `--base-features-path` |
