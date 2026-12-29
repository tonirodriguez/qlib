# Momentum con RD-Agent — hipótesis pre-registradas y protocolo

| Campo | Valor |
|---|---|
| Fecha | 2026-12-29 |
| Objetivo | **Construir la mejor estrategia momentum** con RD-Agent(Q) y `us_data` (no "verificar" una idea) |
| Estado | **Propuesta pre-registrada — pendiente de confirmar decisiones (§1) y de ejecutar** |
| Datos | `~/.qlib/qlib_data/us_data` (esta máquina: hasta 2026-12-16; la de Toni: 2026-12-24) |
| Punto de partida | `work/qlib_work/auditoria_ic_momentum.md`: IC 120d +0,032 (t honesto +0,9), 60d ≈ 0; purged CV ligeramente negativo |

---

## 0. Por qué pre-registrar

Un loop que prueba 10 variantes de momentum y se queda con la mejor es **data snooping** si no se fija antes:
qué se prueba, cómo se mide y cuándo se acepta. Esta lista y el protocolo se escriben **antes** de lanzar el
loop. Si luego se añade o cambia una hipótesis, se anota aquí y cuenta en el número de intentos.

---

## 1. Decisiones (confirmar antes de lanzar)

| Decisión | Propuesta por defecto | Alternativa |
|---|---|---|
| **Universo de evaluación** | `sp500` (composición histórica, 1.180 nombres; sin sesgo de anticipación) | `sp500_liquid` (292 fijos, lo que usa el motor actual; **tiene sesgo de supervivencia**) |
| **Horizonte (etiqueta)** | 20 sesiones: `Ref($close,-21)/Ref($close,-1)-1` | 1 día (comparable con la literatura de IC diario) |
| **Costes** | 5 pb por lado (el estándar del motor) + IBKR en el tramo final | solo IBKR |
| **Objetivo principal** | **Sharpe neto de la cartera en walk-forward** (exceso anualizado como secundario) | Rank IC (señal pura) |
| **Holdout congelado** | 2024-01-01 → 2026-12-09 (el loop no lo ve; una pasada final a mano) | — |
| **Modelo de chat / embeddings** | OpenRouter (`CHAT_MODEL=openrouter/...`, `EMBEDDING_MODEL=openrouter/openai/text-embedding-3-small`) | `nvidia/nemotron-3.5-embed-1b:free` para coste 0 |

---

## 2. Hipótesis (lista pre-registrada, 9 expresiones + 2 de motor propio)

Todas están en `base_features/base_factors.json` (formato `nombre -> expresión` para
`--base-features-path`, validado ejecutándolas en `us_data` el 2026-12-29).

| # | Nombre | Expresión QLib | Razón (literatura) |
|---|---|---|---|
| 1 | `MOM12_1` | `Ref($close, 21) / Ref($close, 252) - 1` | 12-1 clásico: 12 meses saltando el último (Jegadeesh & Titman 1993) |
| 2 | `MOM6_1` | `Ref($close, 21) / Ref($close, 126) - 1` | 6-1: más corto, más rotación, más coste |
| 3 | `MOM3_1` | `Ref($close, 21) / Ref($close, 63) - 1` | 3-1: comprobar si el horizonte corto aporta |
| 4 | `MOM_ACCEL` | `Ref($close, 1) / Ref($close, 63) - Ref($close, 63) / Ref($close, 126)` | aceleración: segundo semestre vs primero |
| 5 | `SHARPE_MOM120` | `Mean(r, 120) / (Std(r, 120) + 1e-12)` con `r = Ref($close,1)/Ref($close,2)-1` | momentum ajustado por riesgo (Sharpe) |
| 6 | `HIGH52` | `$close / Max($close, 252)` | proximidad al máximo de 52 semanas (George & Hwang 2004) |
| 7 | `FROG120` | `(Ref($close,1)/Ref($close,121)-1) / (Sum(Abs(r),120) + 1e-12)` | "frog in the pan": discreción de la información (Da, Gurun & Warachka 2014) |
| 8 | `VOLSCALE_MOM120` | `(Ref($close,1)/Ref($close,121)-1) / (Std(r,120) + 1e-12)` | momentum escalado por volatilidad (Barroso & Santa-Clara 2015) |
| 9 | `MOM_ABS120` | `Greater(Ref($close,1)/Ref($close,121)-1, 0)` | momentum absoluto (time-series) como filtro de mercado |

**Fuera de QLib (requieren el motor propio, `work/estrategias/momentum_*.py`)**:

- **Momentum con control de volatilidad** (vol-managed, `momentum_vt_backtest.py`).
- **Momentum + filtro PEAD** (`momentum_pead_filter_backtest.py`).
- **Banda de rotación / `hold_thresh`** (menos rotación; se puede tocar en `TopkDropoutStrategy`, pero no es un factor).
- **Beta-neutral / residual de mercado** (necesita `^GSPC` y código Python; las expresiones QLib no cruzan instrumentos).

---

## 3. Protocolo de evaluación

1. **Walk-forward por años** (ventanas rodantes train→test), no un único corte.
2. **Holdout congelado** 2024-01-01 → 2026-12-09: el loop nunca lo ve. Una única evaluación final a mano.
3. **Contador de intentos**: anotar cuántas hipótesis se prueban (el `trace` de RD-Agent lo guarda).
4. **Corrección por múltiples pruebas**: deflated Sharpe (Bailey & López de Prado) o BH-FDR sobre el IC
   incremental frente a la librería base (Alpha158).
5. **Criterio de éxito (pre-registrado)**: mejora del Sharpe neto en walk-forward **y** t > 2 con IC medio
   positivo en los años fuera de muestra, sin empeorar el drawdown; y signo confirmado en el holdout.
6. **Ojo con el solape**: con etiqueta a 20 sesiones los IC diarios se solapan ~20× → el ICIR/t de
   `SigAnaRecord` está inflado (ver `Plan_Jubilación.md` §3.3 y `evaluar_stoxx600.py`: t con un IC cada 20
   sesiones).
7. **Costes reales** en la evaluación final: 5 pb + horquilla, y comprobar rotación anual.

---

## 4. Cómo se lanza (resumen; detalle en `README.md`)

```bash
# 1) plantillas US instaladas en el paquete rdagent (y validación de features a us_data)
python work/estrategias/rd_agent/instalar_en_rdagent.py

# 2) datos que usa el coder de factores (h5)
python work/estrategias/rd_agent/generate_data_us.py   # con el Python del env qlib

# 3) loop con la librería base de momentum
python -m rdagent.app.qlib_rd_loop.factor --loop_n 1 \
  --base-features-path work/estrategias/rd_agent/base_features
```

Con `--base-features-path` apuntando a esa subcarpeta, RD-Agent carga `base_factors.json` (las 9
expresiones de arriba) como "conocimiento previo" y se le instruye a no duplicarlas. Tiene que ser la
subcarpeta y no `rd_agent/`: RD-Agent carga todos los `*.py` de la carpeta como código de factores.

---

## 5. Riesgos

- **Data snooping** (§0 y §3): es el riesgo principal.
- **Sesgo de supervivencia** si se evalúa sobre `sp500_liquid` en vez de `sp500`.
- **Sobreajuste del label a 20 sesiones** con solo ~17 observaciones independientes en 19 años.
- **Coste de LLM** del loop: acotar `loop_n`/`step_n` y usar `chat_model_map` (modelo barato para el coder).
- **Mercado y datos**: `us_data` en esta máquina acaba el 2026-12-16; mover `END`/`test_end` al actualizar.
