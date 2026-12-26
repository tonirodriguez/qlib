"""Segunda versión del motor, escrita de otra forma para vigilar a la primera.

`motor_bt.py` trabaja con pesos. Esta lleva una cuenta como la de un bróker:
número de acciones y euros en efectivo. Las reglas son las mismas (ver las
decisiones en `motor_bt.py`), pero no comparte código con él. Si las dos no
coinciden, al menos una está mal.
"""

import math


def backtest_acciones(precios, pesos, coste_bps=0.0, retraso=1, max_sin_precio=10, perdida_baja=0.0):
    """Devuelve la lista con el valor de la cuenta al cierre de cada sesión, empezando con 1."""
    fechas = list(precios.index)
    ordenes = {fechas.index(d) + retraso: pesos.loc[d].to_dict() for d in pesos.index}
    efectivo, acciones, ultimo, ultimo_dia = 1.0, {}, {}, {}
    cuenta = []
    for i, fecha in enumerate(fechas):
        hoy = {a: p for a, p in precios.loc[fecha].items() if not math.isnan(p)}
        for a, p in hoy.items():
            ultimo[a], ultimo_dia[a] = p, i

        for a in [a for a in acciones if i - ultimo_dia[a] >= max_sin_precio]:
            efectivo += acciones.pop(a) * ultimo[a] * (1 - perdida_baja)

        if i in ordenes:
            total = efectivo + sum(k * ultimo[a] for a, k in acciones.items())
            quietas = {a: k * ultimo[a] for a, k in acciones.items() if a not in hoy}
            quiero = {a: total * w for a, w in ordenes[i].items() if a in hoy and w > 0}
            cabe = total - sum(quietas.values())
            if sum(quiero.values()) > cabe:
                escala = cabe / sum(quiero.values())
                quiero = {a: v * escala for a, v in quiero.items()}
            vivas = {a: k * ultimo[a] for a, k in acciones.items() if a in hoy}
            movido = sum(abs(quiero.get(a, 0) - vivas.get(a, 0)) for a in set(quiero) | set(vivas))
            queda = 1 - movido / total * coste_bps / 1e4  # el coste encoge toda la cartera por igual
            acciones = {a: v * queda / ultimo[a] for a, v in {**quietas, **quiero}.items()}
            efectivo = total * queda - sum(k * ultimo[a] for a, k in acciones.items())
        cuenta.append(efectivo + sum(k * ultimo[a] for a, k in acciones.items()))
    return cuenta
