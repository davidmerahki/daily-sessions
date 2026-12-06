#!/usr/bin/env python3
"""Experimentos con growth_multimercado.mdl (PySD) y resumen en resultados.json.

    python analisis_palancas.py

1. Base: ingreso por año, clientes y contribución por frente.
2. Valor de una persona más (comercial o de expansión) en cada frente a 36 meses.
3. Sensibilidad: cada palanca un 30 % abajo y arriba, el resto como en la base.
4. Escenarios de asignación del equipo para 2027 a 2029.
5. Qué tendría que ser verdad para que una persona comercial se pague en cada frente.
6. Meta de USD 300.000 en 2027: el escenario que llega y qué pasa si falla cada supuesto.
"""
import json
import os
import shutil
import tempfile
import warnings

warnings.filterwarnings("ignore")
import pysd  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
F = ["CO IES", "CO empresas", "CO grandes", "MX empresas", "NA IES", "Espana"]
COLS = (["ingreso POK total", "Ingreso acumulado POK", "Contribucion acumulada POK", "clientes totales",
         "comerciales totales"]
        + [f"{b} {k}" for k in F for b in ("Clientes", "Ingreso acumulado", "Contribucion acumulada",
                                             "ingreso por credenciales", "ingreso por licencias", "compras iniciales",
                                             "recompra", "precio por credencial", "ingreso POK",
                                             "ganadas", "abordaje")])

_tmp = tempfile.mkdtemp()
_MODELO = pysd.read_vensim(shutil.copy(os.path.join(AQUI, "growth_multimercado.mdl"), _tmp))


def correr(params=None):
    _MODELO.reload()
    return _MODELO.run(params=params or {}, return_columns=COLS)


def resumen(r):
    acc = r["Ingreso acumulado POK"]
    return {
        "ingreso_2027": float(acc.loc[12]), "ingreso_2028": float(acc.loc[24] - acc.loc[12]),
        "ingreso_2029": float(acc.loc[36] - acc.loc[24]), "ingreso_36": float(acc.loc[36]),
        "ritmo_anual_36": float(r["ingreso POK total"].loc[36] * 12),
        "ritmo_anual_12": float(r["ingreso POK total"].loc[12] * 12),
        "contribucion_12": float(r["Contribucion acumulada POK"].loc[12]),
        "clientes_12": float(r["clientes totales"].loc[12]),
        "contribucion_36": float(r["Contribucion acumulada POK"].loc[36]),
        "clientes_36": float(r["clientes totales"].loc[36]),
        "comerciales_36": float(r["comerciales totales"].loc[36]),
    }


def base_por_frente(r):
    out = {}
    for k in F:
        cred = r[f"ingreso por credenciales {k}"]
        lic = r[f"ingreso por licencias {k}"]
        precio = r[f"precio por credencial {k}"]
        ini = (r[f"compras iniciales {k}"] * precio)
        # integrales mensuales aproximadas con los valores guardados cada mes
        suma = lambda s: float(s.loc[0:35].sum())  # noqa: E731
        out[k] = {
            "clientes_0": float(r[f"Clientes {k}"].loc[0]), "clientes_12": float(r[f"Clientes {k}"].loc[12]),
            "clientes_36": float(r[f"Clientes {k}"].loc[36]),
            "ingreso_2027": float(r[f"Ingreso acumulado {k}"].loc[12]),
            "ingreso_36": float(r[f"Ingreso acumulado {k}"].loc[36]),
            "contribucion_12": float(r[f"Contribucion acumulada {k}"].loc[12]),
            "contribucion_36": float(r[f"Contribucion acumulada {k}"].loc[36]),
            "bruto_primera_compra": suma(ini), "bruto_recompra": suma(cred) - suma(ini), "bruto_licencias": suma(lic),
        }
    return out


def mes_de_recuperacion(base, otro):
    d = otro["Contribucion acumulada POK"] - base["Contribucion acumulada POK"]
    neg = d[d < 0]
    if d.loc[36] < 0:
        return None
    return int(neg.index.max()) + 1 if len(neg) else 0


def main():
    rb = correr()
    res = {"base": resumen(rb), "base_por_frente": base_por_frente(rb)}

    # 2. una persona más por frente
    personas = {}
    for k in F:
        fila = {}
        for tipo, var in (("comercial", f"comerciales asignados {k}"), ("expansion", f"personas de expansion {k}")):
            val = _valor(var)
            r = correr({var: val + 1})
            s = resumen(r)
            fila[tipo] = {"delta_ingreso_36": s["ingreso_36"] - res["base"]["ingreso_36"],
                          "delta_contribucion_36": s["contribucion_36"] - res["base"]["contribucion_36"],
                          "delta_clientes_36": s["clientes_36"] - res["base"]["clientes_36"],
                          "mes_recuperacion": mes_de_recuperacion(rb, r)}
        personas[k] = fila
    res["persona_mas"] = personas

    # 3. sensibilidad +-30 %
    palancas = []
    for k in F:
        for base in ("conversion", "ciclo de venta", "cuentas por comercial al mes", "precio por credencial",
                     "paquete inicial", "emision base por cliente", "fraccion con licencia",
                     "fraccion vendida por aliados", "mercado alcanzable"):
            palancas.append(f"{base} {k}")
    palancas += ["abandono anual sin acompanamiento", "efecto maximo del acompanamiento", "tasa de referidos",
                 "efecto maximo de la red", "comision de aliados", "fraccion de clientes iniciales recurrentes",
                 "cuota mensual de licencia",
                 "clientes por persona de expansion", "alcance maximo mensual", "tiempo para retomar"]
    sens = []
    for p in palancas:
        v = _valor(p)
        if not v:
            continue
        bajo = resumen(correr({p: v * 0.7}))
        alto = resumen(correr({p: min(v * 1.3, 1.0) if _es_fraccion(p) else v * 1.3}))
        sens.append({"palanca": p, "valor": v,
                     "ingreso_bajo": bajo["ingreso_36"], "ingreso_alto": alto["ingreso_36"],
                     "contrib_bajo": bajo["contribucion_36"], "contrib_alto": alto["contribucion_36"]})
    sens.sort(key=lambda s: -abs(s["ingreso_alto"] - s["ingreso_bajo"]))
    res["sensibilidad"] = sens

    # 4. escenarios
    afuera_aliados = {f"{b} {k}": v for k in ("MX empresas", "NA IES", "Espana")
                      for b, v in (("comerciales asignados", 0), ("leads de marketing", 1),
                                   ("fraccion vendida por aliados", 1))}
    colombia = {"comerciales asignados CO empresas": 1.5, "personas de expansion CO IES": 1,
                "personas de expansion CO empresas": 0.5}
    valor = {"personas de expansion CO IES": 1, "personas de expansion CO empresas": 0.5,
             "fraccion con licencia CO IES": 0.2, "fraccion con licencia CO empresas": 0.3,
             "fraccion vendida por aliados CO IES": 0.1}
    afuera_com = {"comerciales asignados MX empresas": 1.25, "comerciales asignados NA IES": 1.25,
                  "comerciales asignados Espana": 1.25}
    reinversion = {"fraccion reinvertida en equipo": 0.4, "peso en la reinversion CO IES": 2,
                   "peso en la reinversion CO empresas": 2, "peso en la reinversion CO grandes": 2,
                   "peso en la reinversion MX empresas": 0.5, "peso en la reinversion NA IES": 0.5,
                   "peso en la reinversion Espana": 0.5}
    grandes = {"comerciales asignados CO grandes": 2, "cuentas por comercial al mes CO grandes": 2.5,
               "conversion CO grandes": 0.25, "ciclo de venta CO grandes": 7.5,
               "personas de expansion CO grandes": 0.5}
    recomendado = colombia | valor | afuera_aliados
    escenarios = {
        "Base: el equipo de hoy": {},
        "Colombia primero: +1 comercial en empresas y 1,5 personas de expansión": colombia,
        "Valor por cliente: acompañamiento, licencias y menos comisión": valor,
        "Abrir afuera: +1 comercial en México, Norteamérica y España": afuera_com,
        "Afuera con aliados: sin comerciales propios, una cuenta al mes por aliados en cada frente": afuera_aliados,
        "Crecimiento financiado: 40 % del ingreso a equipo, repartido hacia Colombia": reinversion,
        "Colombia primero con valor por cliente": colombia | valor,
        "Colombia primero con valor por cliente y afuera con aliados": recomendado,
        "Cuentas grandes: 2 personas, 2,5 cuentas nuevas al mes cada una, 25 % de conversión y ciclo de 7,5 meses":
            grandes,
        "Meta 300k: cuentas grandes, Colombia primero, valor por cliente y afuera con aliados": recomendado | grandes,
        "Todo junto: Colombia primero, valor por cliente, abrir afuera y reinversión":
            colombia | valor | afuera_com | reinversion,
    }
    res["escenarios"] = {n: resumen(correr(p)) | {"cambios": p} for n, p in escenarios.items()}

    # 5. qué tendría que ser verdad para que una persona comercial se pague en 36 meses en cada frente
    equilibrio = {}
    for k in F:
        precio, var = _valor(f"precio por credencial {k}"), f"comerciales asignados {k}"
        uno_mas = {var: _valor(var) + 1}
        base_k = resumen(correr(uno_mas | {}))["contribucion_36"] - res["base"]["contribucion_36"]
        if base_k >= 0:
            equilibrio[k] = 1.0
            continue
        lo, hi = 1.0, 8.0
        for _ in range(25):
            m = (lo + hi) / 2
            con = resumen(correr(uno_mas | {f"precio por credencial {k}": precio * m}))["contribucion_36"]
            sin = resumen(correr({f"precio por credencial {k}": precio * m}))["contribucion_36"]
            lo, hi = (m, hi) if con - sin < 0 else (lo, m)
        equilibrio[k] = hi
    res["multiplicador_de_precio_de_equilibrio"] = equilibrio

    # 6. meta de USD 300.000 en 2027
    meta = recomendado | grandes
    rm = correr(meta)
    ventas = {k: {"ganadas_2027": float(rm[f"ganadas {k}"].loc[0:11].sum()),
                  "abordadas_2027": float(rm[f"abordaje {k}"].loc[0:11].sum()),
                  "ingreso_2027": float(rm[f"Ingreso acumulado {k}"].loc[12]),
                  "clientes_12": float(rm[f"Clientes {k}"].loc[12])} for k in F}
    si_falla = {
        "Ticket promedio de USD 15.000 en vez de 25.000": {"paquete inicial CO grandes": 15000},
        "Conversión de 20 % en vez de 25 %": {"conversion CO grandes": 0.2},
        "Ciclo de 9 meses en vez de 7,5": {"ciclo de venta CO grandes": 9},
        "2 cuentas nuevas por persona al mes en vez de 2,5": {"cuentas por comercial al mes CO grandes": 2},
        "Una persona en cuentas grandes en vez de dos": {"comerciales asignados CO grandes": 1},
        "Todo lo anterior junto": {"paquete inicial CO grandes": 15000, "conversion CO grandes": 0.2,
                                   "ciclo de venta CO grandes": 9, "cuentas por comercial al mes CO grandes": 2,
                                   "comerciales asignados CO grandes": 1},
    }
    res["meta_300k"] = {"cambios": meta, "resumen": resumen(rm), "por_frente": ventas,
                        "si_falla": {n: resumen(correr(meta | p)) | {"cambios": p} for n, p in si_falla.items()}}

    with open(os.path.join(AQUI, "resultados.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(json.dumps(res["base"], indent=1))


def _valor(var):
    _MODELO.reload()
    nombre_py = _MODELO.namespace[var]
    return float(getattr(_MODELO.components, nombre_py)())


def _es_fraccion(p):
    return p.startswith(("conversion", "fraccion"))


if __name__ == "__main__":
    main()
