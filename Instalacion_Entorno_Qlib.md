# Instalación del entorno Qlib en modo desarrollo

Guía para instalar Qlib en modo editable, programar la actualización del mercado americano y lanzarla a mano.

| Elemento | Valor en esta guía |
|---|---|
| Sistema | Ubuntu/Debian |
| Repositorio | `/opt/src/qlib` |
| Entorno conda | `~/anaconda3/envs/qlib` (Python 3.10) |
| Datos US | `~/.qlib/qlib_data/us_data` |
| Logs de las tareas programadas | `/opt/src/qlib/scripts/logs/cron_*.log` |

Si tu repo o tu entorno están en otra ruta, cámbiala en los comandos.

## 1. Requisitos del sistema

```bash
sudo apt update
sudo apt install -y git build-essential cron rsync
```

`build-essential` aporta el compilador de C++ que necesitan las extensiones Cython de Qlib.

Comprueba también los recursos con `free -h` y `df -h ~`. El entorno ocupa unos 1,5 GB y los datos US, unos 1,7 GB, además de los CSV intermedios de las descargas. La actualización completa consume mucha memoria: con menos de 8 GB, usa un solo worker (es el valor por defecto de esta guía).

## 2. Código

Los scripts `update_us_*` son propios y **no vienen en el Qlib de GitHub**. Para instalar en una máquina nueva, copia el repo desde una que ya los tenga:

```bash
sudo mkdir -p /opt/src && sudo chown "$USER" /opt/src
rsync -av --exclude 'scripts/logs' --exclude 'build' --exclude '*.so' \
  USUARIO@MAQUINA:/ruta/a/qlib/ /opt/src/qlib/
cd /opt/src/qlib
```

Comprueba que están:

```bash
ls scripts/update_us_all.py scripts/update_us_qlib_daily.sh scripts/update_us_qlib_rebuild.sh
```

## 3. Entorno conda

```bash
source ~/anaconda3/etc/profile.d/conda.sh   # solo si "conda" no está disponible
conda create -n qlib python=3.10 -y
conda activate qlib
python -m pip install --upgrade pip setuptools wheel cython numpy
```

Qlib admite Python 3.8 a 3.12.

> No instales ni actualices paquetes en este entorno mientras haya una actualización de datos en marcha.

## 4. Paquetes

### 4.1. Instalación recomendada

Desde la raíz del repo y con el entorno activado:

```bash
cd /opt/src/qlib
make prerequisite
pip install -e ".[dev,lint,test,analysis]"
pip install -r scripts/data_collector/yahoo/requirements.txt
pip install -r scripts/data_collector/us_index/requirements.txt
pip install pre-commit
```

- `make prerequisite` compila las extensiones Cython (`rolling` y `expanding`).
- `-e` instala en modo editable: los cambios en los `.py` se aplican sin reinstalar.

### 4.2. Qué instala cada parte

| Origen | Paquetes principales | Para qué |
|---|---|---|
| Base | numpy, pandas, lightgbm, mlflow, cvxpy, pyarrow, matplotlib, jupyter, gym, redis, pymongo | Usar Qlib |
| `dev` | pytest, statsmodels | Tests |
| `lint` | black, pylint, mypy, flake8, nbqa | Formato y calidad del código |
| `test` | yahooquery, baostock, lxml | Tests que usan fuentes de datos |
| `analysis` | plotly, statsmodels | Gráficos e informes |
| Collector `yahoo` | yahooquery, akshare, beautifulsoup4, requests, joblib | Descargar cotizaciones |
| Collector `us_index` | fake-useragent, requests, lxml | Composición de los índices US |
| Aparte | pre-commit | Revisar el código en cada commit |

### 4.3. Opcionales

```bash
pip install torch                 # modelos de PyTorch
pip install -e ".[docs]"          # generar la documentación
pip install -e ".[package]"       # construir y publicar paquetes
pip install -e ".[client]"        # modo cliente de Qlib-Server
```

El extra `rl` (aprendizaje por refuerzo) obliga a usar `numpy<2`. Instálalo en un entorno aparte para no cambiar las versiones de este.

### 4.4. Hooks de git (opcional)

```bash
pre-commit install
```

A partir de ahí, `black` y `flake8` se ejecutan en cada `git commit`.

### 4.5. Si cambias código Cython

Los `.pyx` sí hay que recompilarlos:

```bash
rm -f qlib/data/_libs/*.so
make prerequisite
```

## 5. Datos US

Para una máquina nueva, copia el dataset desde otra cuando no haya ninguna actualización en marcha en el origen:

```bash
mkdir -p ~/.qlib/qlib_data/us_data
rsync -av USUARIO@MAQUINA:.qlib/qlib_data/us_data/ ~/.qlib/qlib_data/us_data/
```

La descarga oficial de datos de Qlib está desactivada temporalmente, así que no cuentes con ella.

## 6. Comprobar la instalación

```bash
cd ~
pip check
python - <<'EOF'
import qlib
from qlib.constant import REG_US
from qlib.data import D
from qlib.data._libs.rolling import rolling_slope   # extensión compilada

qlib.init(provider_uri="~/.qlib/qlib_data/us_data", region=REG_US)
print(qlib.__version__, qlib.__file__)
print(D.features(["AAPL"], ["$close", "$volume"]).tail())
EOF
```

`qlib.__file__` debe apuntar a `/opt/src/qlib/qlib/__init__.py`. Si apunta a `site-packages`, no está en modo editable: repite el paso 4.1.

## 7. Script de lanzamiento

`scripts/run_us_cron.sh daily|rebuild` ya viene en el repo. Lo usan tanto cron como el lanzamiento manual. No necesita conda en el `PATH`, evita que coincidan dos actualizaciones, corta a las 20 horas, guarda un log en `scripts/logs` y avisa si falla.

Busca el entorno en `~/anaconda3/envs/qlib`. Si está en otro sitio, define `QLIB_ENV_DIR`.

## 8. Programar las actualizaciones

| Cuándo | Tipo | Qué recoge |
|---|---|---|
| Martes a viernes, 1:00 | Incremental (`daily`) | Las sesiones de lunes a jueves |
| Sábado, 1:00 | Completa (`rebuild`) | La sesión del viernes, y reescribe los datos desde el día 1 del mes anterior |

Este comando añade las dos tareas y el vigilante, y conserva el resto del crontab. Puedes repetirlo sin duplicarlas:

```bash
crontab -l > ~/crontab.bak 2>/dev/null
{
  crontab -l 2>/dev/null | grep -v 'run_us_cron.sh\|check_us_cron.py'
  echo '0 1 * * 2-5 /opt/src/qlib/scripts/run_us_cron.sh daily'
  echo '0 1 * * 6 /opt/src/qlib/scripts/run_us_cron.sh rebuild'
  echo '15 9,21 * * * mkdir -p /opt/src/qlib/scripts/logs; $HOME/anaconda3/envs/qlib/bin/python /opt/src/qlib/scripts/check_us_cron.py --fix >> /opt/src/qlib/scripts/logs/check_us_cron.log 2>&1'
} | crontab -
crontab -l
```

Comprueba que cron está activo y que la zona horaria es `Europe/Madrid`:

```bash
systemctl is-active cron
timedatectl | grep -i zone
```

### Vigilancia

Cron no recupera las tareas que se pierde, por ejemplo si el equipo estaba apagado a la 1:00. De eso se ocupa `scripts/check_us_cron.py`, que cron lanza a las 9:15 y a las 21:15: si falta la última sesión, lanza la actualización (una sola vez por sesión) y avisa.

Para ver el estado en cualquier momento, sin cambiar nada:

```bash
~/anaconda3/envs/qlib/bin/python /opt/src/qlib/scripts/check_us_cron.py
```

Los avisos son opcionales. Se configuran en el `.env` de la raíz del repo, que git ignora:

- `NOTIFY_BOT_TOKEN` y `NOTIFY_CHAT_ID`: bot de Telegram. Pruébalo con `check_us_cron.py --test`.
- `HEALTHCHECK_URL`: dirección de un servicio como healthchecks.io, que te avisa si deja de recibir llamadas. Es la única forma de enterarte si el equipo está apagado.

Para quitar las tareas:

```bash
crontab -l | grep -v 'run_us_cron.sh\|check_us_cron.py' | crontab -
```

## 9. Lanzar la actualización completa a mano

**1. Comprueba que no hay otra en marcha.** No debe salir nada:

```bash
pgrep -af "update_us_all.py|dump_bin"
```

**2. Haz una copia de los datos** (recomendable; ocupa unos 1,7 GB):

```bash
cp -a ~/.qlib/qlib_data/us_data ~/.qlib/qlib_data/us_data.bak_$(date +%Y%m%d)
```

**3. Lánzala.** Sigue aunque cierres la terminal:

```bash
nohup /opt/src/qlib/scripts/run_us_cron.sh rebuild >/dev/null 2>&1 &
```

**4. Sigue el log:**

```bash
tail -f "$(ls -t /opt/src/qlib/scripts/logs/cron_rebuild_*.log | head -1)"
```

`Ctrl+C` cierra el seguimiento, no la actualización.

**5. Comprueba el resultado.** El log debe acabar en `FIN rc=0`, y la última fecha debe ser la de la última sesión cerrada:

```bash
tail -1 ~/.qlib/qlib_data/us_data/calendars/day.txt
```

Es mejor lanzarla con Wall Street cerrado (normalmente a partir de las 22:00, hora de Madrid), para no descargar una sesión a medias.

### Variantes

```bash
# Incremental a mano
/opt/src/qlib/scripts/run_us_cron.sh daily

# Más rápida, si hay memoria de sobra
NORMALIZE_MAX_WORKERS=2 /opt/src/qlib/scripts/run_us_cron.sh rebuild

# Consultando también la lista externa de símbolos
US_ALL_UNIVERSE_MODE=full /opt/src/qlib/scripts/run_us_cron.sh rebuild
```

Por defecto se usa `known`, que trabaja con los símbolos ya conocidos y puede no incorporar empresas recién cotizadas. `full` consulta una fuente externa que se colgó varias veces en noviembre de 2026, así que pruébalo a mano y vigila el log.

### Restaurar la copia

Con ninguna actualización en marcha, y cambiando `AAAAMMDD` por la fecha de la copia:

```bash
cd ~/.qlib/qlib_data
mv us_data us_data.fallido && cp -a us_data.bak_AAAAMMDD us_data
```

Cuando compruebes que todo va bien, borra las copias que no necesites.

## 10. Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `conda: command not found` | Conda no está en el `PATH` | `source ~/anaconda3/etc/profile.d/conda.sh` |
| `ModuleNotFoundError: qlib.data._libs.rolling` | Extensiones sin compilar | `make prerequisite` |
| `BrokenProcessPool` o `rc=137` | Falta de memoria | Cierra programas, usa un worker o amplía la swap. Confírmalo con `sudo dmesg -T \| grep -i "killed process"` |
| `EOFError: EOF when reading a line` | Dataset incoherente: intenta descargarlo de cero y pide confirmación | Restaura una copia buena |
| `SALTADO` en el log | Ya había otra actualización | Mira con `pgrep` si avanza o está colgada |
| No hay log a la 1:00 | Equipo apagado, suspendido o cron parado | Lánzala a mano y revisa `systemctl status cron` |
| Faltan datos de un lunes o del día siguiente a un festivo | `update_us_all.py` sin los arreglos de noviembre de 2026 | Ver debajo |

Para saber si tu copia tiene esos arreglos:

```bash
grep -c "US_ALL_INCREMENTAL_LOOKBACK_SESSIONS\|US_ALL_SOURCE_TIMEOUT" /opt/src/qlib/scripts/update_us_all.py
```

Si devuelve `0`, trae la versión corregida de `update_us_all.py` antes de confiar en las actualizaciones incrementales. La completa repara los huecos que caigan dentro de su ventana.
