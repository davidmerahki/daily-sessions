#!/usr/bin/env python3
"""Genera growth_multimercado.mdl: modelo de dinámica de sistemas del growth de
POK en cinco frentes (Colombia instituciones, Colombia empresas, México
empresas, Norteamérica instituciones hispanas y España), con las cuentas grandes de
Colombia como un segmento aparte, y tablero_config.json.

Este script es la fuente de verdad: para cambiar el modelo, edita los
parámetros de FRENTES, las ecuaciones o el diagrama aquí y vuelve a ejecutarlo:

    python generar_modelo.py            # escribe el .mdl y tablero_config.json

Cada frente tiene la misma estructura (cuentas, negociación, clientes, créditos
de credenciales, equipo comercial e ingreso); cambian sus parámetros. Los
valores marcados DATO salen de HubSpot y del reporte de ventas confirmadas al
5-dic-2026; los marcados SUPUESTO son hipótesis para reemplazar con datos.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", ".claude", "skills", "vensim", "scripts"))
from mdlgen import Sketch, build, eq, level, group, join  # noqa: E402

SALIDA = os.path.join(AQUI, "growth_multimercado.mdl")
CONFIG = os.path.join(AQUI, "tablero_config.json")

UNIDADES = (
    "Cuenta,Cuentas",
    "Credencial,Credenciales",
    "Persona,Personas",
)

# ---------------------------------------------------------------------------
# Parámetros por frente: (valor, rango de la palanca, comentario)
# ---------------------------------------------------------------------------
FRENTES = [
    dict(
        k="CO IES", grupo="colombia instituciones", titulo="Colombia: instituciones educativas",
        vista="2 Colombia instituciones",
        mercado=(1000, "[100,3000,50]", "SUPUESTO: IES, ETDH, técnicas y tecnológicas y redes de colegios alcanzables. "
                 "HubSpot tiene 773 organizaciones de Colombia en el universo de POK (5-dic-2026)."),
        clientes=(6, "[0,100,1]", "DATO reporte 5-dic-2026: Polisalle, Unipáez, Uniandes y Unicafam compraron en 2026; "
                  "UNAL Medellín y San Buenaventura Cali confirmaron compras que empiezan en 2027."),
        negociacion=(47, "[0,300,1]", "DATO reporte 5-dic-2026: 58 cuentas de Colombia entre discovery y cierre siguen "
                     "calientes o tibias; unas 50 son instituciones educativas. UNAD, UNAL nacional y Univalle "
                     "pasan a cuentas grandes."),
        comerciales=(1.5, "[0,10,0.25]", "PALANCA: personas comerciales dedicadas al frente (hoy JD y parte de Francely)."),
        productividad=(4, "[1,10,0.5]", "DATO aproximado: unas 6 cuentas por mes pasan a discovery en Colombia con 1,5 "
                       "personas dedicadas."),
        leads=(0.5, "[0,10,0.5]", "PALANCA: cuentas por mes que llegan solas a negociación (registros gratis, T1, eventos)."),
        ciclo=(9.8, "[2,24,0.5]", "DATO HubSpot: meses desde la propuesta hasta la decisión (58 cuentas activas / unas 6 "
               "decisiones por mes)."),
        conversion=(0.15, "[0.05,0.6,0.01]", "DATO reporte 5-dic-2026: unas 0,75 instituciones ganadas al mes (ventas "
                    "confirmadas) sobre unas 5 decisiones al mes. HubSpot da 24 % porque marca como ganados "
                    "negocios sin confirmar."),
        paquete=(1000, "[100,10000,100]", "DATO: la compra típica es el paquete de 1.000 credenciales."),
        precio=(1.0, "[0.2,3,0.05]", "DATO reporte: precio promedio por credencial vendida a instituciones en 2026 "
                "(NFT a USD 1,0 a 1,5 y Blockchain Verify a USD 0,30)."),
        emision=(60, "[10,500,10]", "SUPUESTO: credenciales que emite al mes un cliente sin acompañamiento."),
        licencia=(0.05, "[0,1,0.05]", "SUPUESTO: fracción de clientes con licencia anual de Blockchain Verify o add-ons."),
        aliados=(0.2, "[0,1,0.05]", "SUPUESTO: fracción de las ventas que llega por aliados (merahki, Víctor en Cali)."),
        expansion=(0.25, "[0,5,0.25]", "PALANCA: personas dedicadas a acompañar la emisión y la recompra."),
        costo=(1500, "[500,8000,100]", "SUPUESTO: costo mensual de una persona comercial en Colombia, en USD."),
    ),
    dict(
        k="CO empresas", grupo="colombia empresas", titulo="Colombia: empresas",
        vista="3 Colombia empresas",
        mercado=(300, "[50,2000,50]", "SUPUESTO: cajas de compensación, gremios, cámaras, empresas con universidad "
                 "corporativa y salud (EPS y farmacéuticas)."),
        clientes=(2, "[0,100,1]", "DATO reporte 5-dic-2026: Confa y Fedesoft compraron en 2026. Comfandi está en "
                  "cuentas grandes."),
        negociacion=(7, "[0,200,1]", "DATO aproximado: cuentas no educativas activas en el pipeline (GIZ, Cámara Colombo "
                     "Japonesa, FOSC, Roche y otras). Unicafam para Nueva EPS está en cuentas grandes."),
        comerciales=(0.5, "[0,10,0.25]", "PALANCA: personas comerciales dedicadas al frente (hoy parte del tiempo de Francely y de David)."),
        productividad=(3, "[1,10,0.5]", "SUPUESTO: cuentas nuevas en negociación por persona al mes."),
        leads=(0, "[0,10,0.5]", "PALANCA: cuentas por mes que llegan solas (merahki, eventos, alianzas)."),
        ciclo=(6, "[2,24,0.5]", "SUPUESTO: meses de la propuesta a la decisión en empresas."),
        conversion=(0.3, "[0.05,0.6,0.01]", "DATO aproximado: unas 0,4 empresas ganadas al mes (Comfandi, Confa y "
                    "Fedesoft) sobre unas 1,3 decisiones al mes."),
        paquete=(1500, "[100,10000,100]", "SUPUESTO: primera compra de una empresa, en credenciales."),
        precio=(1.0, "[0.2,3,0.05]", "DATO reporte: Comfandi, Confa (USD 0,30) y Fedesoft (USD 1,50)."),
        emision=(100, "[10,500,10]", "SUPUESTO: credenciales que emite al mes una empresa sin acompañamiento."),
        licencia=(0.15, "[0,1,0.05]", "SUPUESTO: fracción de clientes con licencia anual o add-ons."),
        aliados=(0.1, "[0,1,0.05]", "SUPUESTO: fracción de las ventas que llega por aliados."),
        expansion=(0, "[0,5,0.25]", "PALANCA: personas dedicadas a acompañar la emisión y la recompra."),
        costo=(1500, "[500,8000,100]", "SUPUESTO: costo mensual de una persona comercial en Colombia, en USD."),
    ),
    dict(
        k="CO grandes", grupo="colombia cuentas grandes", titulo="Colombia: cuentas grandes",
        vista="4 Colombia cuentas grandes",
        mercado=(150, "[20,1000,10]", "SUPUESTO: cuentas de Colombia que pueden comprar 10.000 credenciales o más: las 43 "
                 "cajas de compensación, EPS y aseguradoras, universidades de más de 20.000 estudiantes, SENA, gremios "
                 "y cámaras de comercio."),
        clientes=(1, "[0,100,1]", "DATO reporte 5-dic-2026: Comfandi compró USD 9.250 en 2026."),
        negociacion=(4, "[0,200,1]", "DATO reporte 5-dic-2026: UNAD (USD 70.000 cotizado), Unicafam para Nueva EPS "
                     "(USD 40.000 cotizado), UNAL nacional y Univalle (calientes, sin cotización)."),
        comerciales=(0.25, "[0,10,0.25]", "PALANCA: personas dedicadas a cuentas grandes (hoy parte del tiempo de "
                     "David, que hace el lobby y el cierre)."),
        productividad=(2, "[0.5,10,0.5]", "SUPUESTO: cuentas grandes nuevas en negociación por persona al mes."),
        leads=(0, "[0,10,0.5]", "PALANCA: cuentas grandes por mes que llegan solas (referidos, eventos, merahki)."),
        ciclo=(9, "[2,24,0.5]", "SUPUESTO: meses de la propuesta a la decisión; deciden con comité y presupuesto anual."),
        conversion=(0.2, "[0.05,0.6,0.01]", "SUPUESTO: sin historia suficiente de cuentas grandes."),
        paquete=(25000, "[1000,100000,1000]", "SUPUESTO: primera compra promedio de una cuenta grande, en credenciales: "
                 "entre Comfandi (USD 9.250 vendido) y Nueva EPS (USD 40.000) y UNAD (USD 70.000) cotizados."),
        precio=(1.0, "[0.2,3,0.05]", "SUPUESTO: precio promedio por credencial en volumen."),
        emision=(1000, "[100,10000,100]", "SUPUESTO: credenciales que emite al mes una cuenta grande sin acompañamiento."),
        licencia=(0.3, "[0,1,0.05]", "SUPUESTO: fracción de cuentas grandes con licencia anual o add-ons."),
        aliados=(0, "[0,1,0.05]", "SUPUESTO: las cuentas grandes se venden directo."),
        expansion=(0, "[0,5,0.25]", "PALANCA: personas dedicadas a acompañar la emisión y la recompra."),
        costo=(2000, "[500,8000,100]", "SUPUESTO: costo mensual de una persona para cuentas grandes en Colombia, en USD."),
    ),
    dict(
        k="MX empresas", grupo="mexico empresas", titulo="México: empresas",
        vista="5 Mexico empresas",
        mercado=(500, "[50,5000,50]", "SUPUESTO: empresas mexicanas con formación interna o certificación de competencias. "
                 "HubSpot tiene 735 organizaciones de México, en su mayoría universidades."),
        clientes=(0, "[0,100,1]", "DATO: POK México no tiene clientes empresa. UniverMilenium es universidad y queda fuera."),
        negociacion=(0, "[0,200,1]", "DATO: el pipeline POK México tiene universidades, no empresas."),
        comerciales=(0.25, "[0,10,0.25]", "PALANCA: personas comerciales dedicadas al frente."),
        productividad=(3, "[1,10,0.5]", "SUPUESTO: cuentas nuevas en negociación por persona al mes."),
        leads=(0, "[0,10,0.5]", "PALANCA: cuentas por mes que llegan solas (aliados, eventos)."),
        ciclo=(6, "[2,24,0.5]", "SUPUESTO: meses de la propuesta a la decisión."),
        conversion=(0.2, "[0.05,0.6,0.01]", "SUPUESTO: mercado nuevo, sin datos de conversión."),
        paquete=(1500, "[100,10000,100]", "SUPUESTO: primera compra, en credenciales."),
        precio=(1.2, "[0.2,3,0.05]", "SUPUESTO: precio promedio por credencial (UniverMilenium pagó USD 1,10)."),
        emision=(100, "[10,500,10]", "SUPUESTO: credenciales que emite al mes una empresa sin acompañamiento."),
        licencia=(0.1, "[0,1,0.05]", "SUPUESTO: fracción de clientes con licencia anual o add-ons."),
        aliados=(0.3, "[0,1,0.05]", "SUPUESTO: fracción de las ventas que llega por aliados."),
        expansion=(0, "[0,5,0.25]", "PALANCA: personas dedicadas a acompañar la emisión y la recompra."),
        costo=(2500, "[500,8000,100]", "SUPUESTO: costo mensual de una persona comercial en México, en USD."),
    ),
    dict(
        k="NA IES", grupo="norteamerica instituciones", titulo="Norteamérica: instituciones hispanas",
        vista="6 Norteamerica instituciones",
        mercado=(600, "[50,3000,50]", "SUPUESTO: instituciones de habla hispana en Estados Unidos, Puerto Rico y Canadá "
                 "(Hispanic-Serving Institutions y academias). HubSpot tiene 114 organizaciones de esos países."),
        clientes=(1, "[0,100,1]", "DATO reporte: Cultural Agents (Estados Unidos) compró en abril de 2026."),
        negociacion=(1, "[0,200,1]", "DATO HubSpot: CUC University (Miami) en discovery."),
        comerciales=(0.25, "[0,10,0.25]", "PALANCA: personas comerciales dedicadas al frente."),
        productividad=(3, "[1,10,0.5]", "SUPUESTO: cuentas nuevas en negociación por persona al mes."),
        leads=(0, "[0,10,0.5]", "PALANCA: cuentas por mes que llegan solas (aliados, HACU, eventos)."),
        ciclo=(9, "[2,24,0.5]", "SUPUESTO: meses de la propuesta a la decisión."),
        conversion=(0.2, "[0.05,0.6,0.01]", "SUPUESTO: mercado nuevo, sin datos de conversión."),
        paquete=(1000, "[100,10000,100]", "DATO aproximado: Cultural Agents y Rush Academy compraron 1.000 credenciales."),
        precio=(1.5, "[0.2,3,0.05]", "DATO reporte: USD 1,50 por credencial NFT."),
        emision=(60, "[10,500,10]", "SUPUESTO: credenciales que emite al mes un cliente sin acompañamiento."),
        licencia=(0.1, "[0,1,0.05]", "SUPUESTO: fracción de clientes con licencia anual o add-ons."),
        aliados=(0.3, "[0,1,0.05]", "SUPUESTO: fracción de las ventas que llega por aliados."),
        expansion=(0, "[0,5,0.25]", "PALANCA: personas dedicadas a acompañar la emisión y la recompra."),
        costo=(4000, "[500,10000,100]", "SUPUESTO: costo mensual de una persona comercial para este frente, en USD."),
    ),
    dict(
        k="Espana", grupo="espana", titulo="España: instituciones y empresas",
        vista="7 Espana",
        mercado=(400, "[50,3000,50]", "SUPUESTO: universidades, escuelas de negocio, centros de FP y empresas. HubSpot "
                 "tiene 162 organizaciones de España."),
        clientes=(0, "[0,100,1]", "DATO: POK España no tiene clientes."),
        negociacion=(5, "[0,200,1]", "DATO HubSpot: 4 negocios en discovery y 1 en seguimiento de propuesta."),
        comerciales=(0.25, "[0,10,0.25]", "PALANCA: personas comerciales dedicadas al frente."),
        productividad=(3, "[1,10,0.5]", "SUPUESTO: cuentas nuevas en negociación por persona al mes."),
        leads=(0, "[0,10,0.5]", "PALANCA: cuentas por mes que llegan solas."),
        ciclo=(9, "[2,24,0.5]", "SUPUESTO: meses de la propuesta a la decisión."),
        conversion=(0.2, "[0.05,0.6,0.01]", "SUPUESTO: mercado nuevo, sin datos de conversión."),
        paquete=(1000, "[100,10000,100]", "SUPUESTO: primera compra, en credenciales."),
        precio=(1.5, "[0.2,3,0.05]", "SUPUESTO: precio promedio por credencial, en USD."),
        emision=(60, "[10,500,10]", "SUPUESTO: credenciales que emite al mes un cliente sin acompañamiento."),
        licencia=(0.1, "[0,1,0.05]", "SUPUESTO: fracción de clientes con licencia anual o add-ons."),
        aliados=(0.3, "[0,1,0.05]", "SUPUESTO: fracción de las ventas que llega por aliados."),
        expansion=(0, "[0,5,0.25]", "PALANCA: personas dedicadas a acompañar la emisión y la recompra."),
        costo=(3500, "[500,10000,100]", "SUPUESTO: costo mensual de una persona comercial en España, en USD."),
    ),
]

# efecto de red entre instituciones y empresas en Colombia: frente -> frente que lo alimenta
RED = {"CO IES": ("CO empresas", "clientes de referencia de empresas"),
       "CO empresas": ("CO IES", "clientes de referencia de instituciones")}


def ecuaciones_frente(f):
    k = f["k"]

    def p(nombre, clave, unidad):
        v, rng, com = f[clave]
        return eq(f"{nombre} {k}", str(v), unidad, com, rng)

    if k in RED:
        otro, ref = RED[k]
        red = eq(f"efecto de la red {k}",
                 f"1+activar red Colombia*efecto maximo de la red*MIN(1,Clientes {otro}/{ref})", "Dmnl",
                 "Cuánto sube la conversión porque el otro lado del ecosistema colombiano ya usa POK: empresas que "
                 "piden la credencial a las instituciones e instituciones que forman el talento de las empresas.")
        conv = eq(f"conversion efectiva {k}", f"MIN(1,conversion {k}*efecto de la red {k})", "Dmnl",
                  "Conversión con el efecto de la red de Colombia.")
    else:
        red = ""
        conv = eq(f"conversion efectiva {k}", f"conversion {k}", "Dmnl",
                  "Conversión del frente (este frente no tiene efecto de red en el modelo).")

    return join(
        group(f["grupo"], f"{f['titulo']}: cuentas, negociación, clientes, emisión, equipo e ingreso."),
        # --- cuentas y negociación
        level(f"Cuentas por abordar {k}", f"retomadas {k}-abordaje {k}",
              f"mercado alcanzable {k}-clientes iniciales {k}-negociaciones iniciales {k}", "Cuenta",
              "Cuentas del mercado alcanzable que todavía no están en negociación ni son clientes.", "[0,?]"),
        level(f"Cuentas en negociacion {k}", f"abordaje {k}-ganadas {k}-perdidas {k}",
              f"negociaciones iniciales {k}", "Cuenta",
              "Cuentas entre discovery y sesión de cierre.", "[0,?]"),
        level(f"Cuentas en pausa {k}", f"perdidas {k}-retomadas {k}", "0", "Cuenta",
              "Negociaciones perdidas o para retomar: vuelven a estar disponibles después de un tiempo.", "[0,?]"),
        eq(f"abordaje {k}",
           f"activar frente {k}*(MIN(Comerciales {k}*cuentas por comercial al mes {k}+leads de marketing {k},"
           f"Cuentas por abordar {k}*alcance maximo mensual)+referidos {k})",
           "Cuenta/Month",
           "Cuentas que pasan a negociación: trabajo comercial, leads que llegan solos y referidos de clientes, "
           "con un tope por mes sobre las cuentas disponibles."),
        eq(f"referidos {k}",
           f"activar referidos*tasa de referidos*Clientes {k}*Cuentas por abordar {k}/mercado alcanzable {k}",
           "Cuenta/Month", "Cuentas que llegan a negociación por recomendación de un cliente (bucle R1)."),
        eq(f"ganadas {k}", f"Cuentas en negociacion {k}/ciclo de venta {k}*conversion efectiva {k}", "Cuenta/Month",
           "Negociaciones que se cierran con compra."),
        eq(f"perdidas {k}", f"Cuentas en negociacion {k}/ciclo de venta {k}*(1-conversion efectiva {k})",
           "Cuenta/Month", "Negociaciones que se pierden o quedan para retomar."),
        eq(f"retomadas {k}", f"Cuentas en pausa {k}/tiempo para retomar", "Cuenta/Month",
           "Cuentas en pausa que vuelven a estar disponibles."),
        red,
        conv,
        # --- clientes: primer paquete y recurrentes (cadena de envejecimiento)
        level(f"Clientes en primer paquete {k}", f"ganadas {k}-paso a recurrentes {k}-abandono en primer paquete {k}",
              f"clientes iniciales {k}*(1-fraccion de clientes iniciales recurrentes)", "Cuenta",
              "Clientes que todavía están emitiendo su primera compra.", "[0,?]"),
        level(f"Clientes recurrentes {k}", f"paso a recurrentes {k}-abandono de recurrentes {k}",
              f"clientes iniciales {k}*fraccion de clientes iniciales recurrentes", "Cuenta",
              "Clientes que ya emitieron su primer paquete y compran lo que emiten.", "[0,?]"),
        eq(f"Clientes {k}", f"Clientes en primer paquete {k}+Clientes recurrentes {k}", "Cuenta",
           "Clientes activos del frente."),
        eq(f"paso a recurrentes {k}", f"Clientes en primer paquete {k}/meses para emitir el primer paquete {k}",
           "Cuenta/Month", "Clientes que terminan de emitir su primer paquete y empiezan a recomprar."),
        eq(f"meses para emitir el primer paquete {k}", f"paquete inicial {k}/emision por cliente {k}", "Month",
           "Cuánto tarda un cliente en usar su primera compra. Un cliente acompañado la usa antes."),
        eq(f"abandono en primer paquete {k}", f"Clientes en primer paquete {k}*abandono anual {k}/meses por ano",
           "Cuenta/Month", "Clientes que dejan de emitir antes de terminar su primer paquete."),
        eq(f"abandono de recurrentes {k}", f"Clientes recurrentes {k}*abandono anual {k}/meses por ano",
           "Cuenta/Month", "Clientes recurrentes que dejan de comprar."),
        eq(f"abandono anual {k}",
           f"abandono anual sin acompanamiento*(1-reduccion maxima del abandono*acompanamiento {k})", "Dmnl",
           "Fracción de clientes que se va en un año: baja cuando el cliente está acompañado (bucle B)."),
        eq(f"acompanamiento {k}",
           f"MIN(1,ZIDZ(personas de expansion {k}*clientes por persona de expansion,Clientes {k}))", "Dmnl",
           "Fracción de clientes que el equipo de expansión alcanza a acompañar (0 a 1). Baja cuando los clientes "
           "crecen más que el equipo."),
        # --- emisión y compras
        eq(f"emision por cliente {k}",
           f"emision base por cliente {k}*(1+efecto maximo del acompanamiento*acompanamiento {k})",
           "Credencial/(Cuenta*Month)",
           "Credenciales que emite al mes un cliente: más si está acompañado (más programas y unidades)."),
        eq(f"emision {k}", f"Clientes {k}*emision por cliente {k}", "Credencial/Month",
           "Credenciales emitidas al mes en el frente."),
        eq(f"compras iniciales {k}", f"ganadas {k}*paquete inicial {k}", "Credencial/Month",
           "Credenciales de la primera compra de cada cliente nuevo."),
        eq(f"recompra {k}", f"Clientes recurrentes {k}*emision por cliente {k}", "Credencial/Month",
           "Credenciales que vuelven a comprar los clientes recurrentes: lo que emiten. Sin emisión no hay "
           "recompra."),
        # --- ingreso
        eq(f"ingreso por credenciales {k}", f"(compras iniciales {k}+recompra {k})*precio por credencial {k}",
           "USD/Month", "Ingreso por venta de credenciales."),
        eq(f"ingreso por licencias {k}", f"Clientes {k}*fraccion con licencia {k}*cuota mensual de licencia",
           "USD/Month", "Ingreso por licencias anuales (Blockchain Verify) y add-ons, prorrateado por mes."),
        eq(f"ingreso POK {k}",
           f"(ingreso por credenciales {k}+ingreso por licencias {k})*(1-fraccion vendida por aliados {k}"
           f"*comision de aliados)",
           "USD/Month", "Ingreso que se queda POK después de la comisión de los aliados."),
        level(f"Ingreso acumulado {k}", f"ingreso POK {k}", "0", "USD", "Ingreso de POK acumulado desde enero de 2027.",
              "[0,?]"),
        # --- equipo
        level(f"Comerciales {k}", f"ajuste del equipo {k}", f"comerciales asignados {k}", "Persona",
              "Personas comerciales trabajando en el frente.", "[0,?]"),
        eq(f"ajuste del equipo {k}", f"(comerciales objetivo {k}-Comerciales {k})/tiempo de contratacion",
           "Persona/Month", "Contrataciones (o salidas) para llegar al equipo objetivo."),
        eq(f"comerciales objetivo {k}", f"activar frente {k}*(comerciales asignados {k}+comerciales financiados {k})",
           "Persona", "Equipo que se busca: el asignado más el que paga la reinversión del ingreso."),
        eq(f"comerciales financiados {k}",
           f"presupuesto de reinversion*ZIDZ(peso en la reinversion {k},suma de pesos de reinversion)"
           f"/costo por comercial {k}",
           "Persona", "Personas adicionales que paga la parte del ingreso que se reinvierte en este frente (bucle R)."),
        eq(f"costo mensual del frente {k}",
           f"Comerciales {k}*costo por comercial {k}+personas de expansion {k}*costo mensual por persona de expansion"
           f"+activar frente {k}*leads de marketing {k}*costo por cuenta de marketing",
           "USD/Month", "Costo comercial, de acompañamiento y de marketing del frente."),
        eq(f"contribucion del frente {k}", f"ingreso POK {k}-costo mensual del frente {k}", "USD/Month",
           "Ingreso de POK menos el costo del frente."),
        level(f"Contribucion acumulada {k}", f"contribucion del frente {k}", "0", "USD",
              "Contribución acumulada desde enero de 2027.", "[?,?]"),
        eq(f"ingreso anual por cliente {k}", f"ZIDZ(ingreso POK {k}*meses por ano,Clientes {k})", "USD/Cuenta",
           "Ingreso anualizado de POK por cliente activo."),
        eq(f"ingreso anual por comercial {k}", f"ZIDZ(ingreso POK {k}*meses por ano,Comerciales {k})", "USD/Persona",
           "Ingreso anualizado de POK por persona comercial."),
        # --- parámetros
        p("mercado alcanzable", "mercado", "Cuenta"),
        p("clientes iniciales", "clientes", "Cuenta"),
        p("negociaciones iniciales", "negociacion", "Cuenta"),
        p("comerciales asignados", "comerciales", "Persona"),
        p("cuentas por comercial al mes", "productividad", "Cuenta/(Persona*Month)"),
        p("leads de marketing", "leads", "Cuenta/Month"),
        p("ciclo de venta", "ciclo", "Month"),
        p("conversion", "conversion", "Dmnl"),
        p("paquete inicial", "paquete", "Credencial/Cuenta"),
        p("precio por credencial", "precio", "USD/Credencial"),
        p("emision base por cliente", "emision", "Credencial/(Cuenta*Month)"),
        p("fraccion con licencia", "licencia", "Dmnl"),
        p("fraccion vendida por aliados", "aliados", "Dmnl"),
        p("personas de expansion", "expansion", "Persona"),
        p("costo por comercial", "costo", "USD/(Persona*Month)"),
        eq(f"peso en la reinversion {k}", "1", "Dmnl",
           "PALANCA: peso relativo del frente en el reparto del ingreso que se reinvierte en equipo.", "[0,5,0.5]"),
        eq(f"activar frente {k}", "1", "Dmnl",
           "INTERRUPTOR: 1 = el frente se trabaja; 0 = no se busca ninguna cuenta nueva en el frente.", "[0,1,1]"),
    )


def suma(base):
    return "+".join(f"{base} {f['k']}" for f in FRENTES)


GLOBALES = join(
    group("pok total", "POK como compañía: ingreso, costo, contribución y reinversión en equipo."),
    eq("ingreso POK total", suma("ingreso POK"), "USD/Month", "Ingreso mensual de POK en los frentes."),
    eq("ingreso anualizado POK", "ingreso POK total*meses por ano", "USD",
       "Ingreso mensual por doce: a qué ritmo anual factura POK en ese mes."),
    level("Ingreso acumulado POK", "ingreso POK total", "0", "USD", "Ingreso de POK acumulado desde enero de 2027.",
          "[0,?]"),
    eq("costo total de los frentes", suma("costo mensual del frente"), "USD/Month",
       "Costo comercial, de acompañamiento y de marketing de los frentes."),
    eq("contribucion total", "ingreso POK total-costo total de los frentes", "USD/Month",
       "Ingreso menos costo de los frentes (no incluye producto ni administración)."),
    level("Contribucion acumulada POK", "contribucion total", "0", "USD", "Contribución acumulada desde enero de 2027.",
          "[?,?]"),
    eq("clientes totales", suma("Clientes"), "Cuenta", "Clientes activos en los frentes."),
    eq("comerciales totales", suma("Comerciales"), "Persona", "Personas comerciales en los frentes."),
    eq("emision total", suma("emision"), "Credencial/Month", "Credenciales emitidas al mes en los frentes."),
    eq("ingreso percibido", "SMOOTH(ingreso POK total,tiempo para percibir el ingreso)", "USD/Month",
       "Ingreso promedio reciente, el que se usa para decidir cuánto reinvertir."),
    eq("presupuesto de reinversion", "fraccion reinvertida en equipo*ingreso percibido", "USD/Month",
       "Parte del ingreso que se reinvierte en personas comerciales (bucle R de crecimiento financiado)."),
    eq("suma de pesos de reinversion", suma("peso en la reinversion"), "Dmnl",
       "Suma de los pesos con que se reparte la reinversión entre frentes."),
    eq("fraccion reinvertida en equipo", "0", "Dmnl",
       "PALANCA: fracción del ingreso de POK que se reinvierte en equipo comercial.", "[0,0.8,0.05]"),
    eq("tiempo para percibir el ingreso", "3", "Month", "SUPUESTO: meses de ingreso que se promedian para decidir.",
       "[1,12,1]"),
    group("comercial", "Parámetros comunes del trabajo comercial."),
    eq("alcance maximo mensual", "0.08", "1/Month",
       "SUPUESTO: fracción máxima de las cuentas disponibles que se puede abordar en un mes.", "[0.01,0.3,0.01]"),
    eq("tasa de referidos", "0.015", "1/Month",
       "SUPUESTO: cuentas nuevas en negociación por cliente al mes cuando todo el mercado está disponible.",
       "[0,0.1,0.005]"),
    eq("activar referidos", "1", "Dmnl", "INTERRUPTOR del bucle R1 de referidos.", "[0,1,1]"),
    eq("tiempo para retomar", "6", "Month",
       "SUPUESTO: meses hasta volver a abordar una cuenta perdida (etapa Retomar en 3 a 6 meses).", "[1,24,1]"),
    eq("tiempo de contratacion", "3", "Month", "SUPUESTO: meses para contratar y que una persona nueva produzca.",
       "[1,12,1]"),
    eq("costo por cuenta de marketing", "150", "USD/Cuenta",
       "SUPUESTO: costo de que una cuenta llegue sola a negociación por marketing.", "[0,2000,50]"),
    group("red colombia", "Efecto de red entre instituciones y empresas en Colombia."),
    eq("activar red Colombia", "1", "Dmnl", "INTERRUPTOR del bucle R2 de red entre instituciones y empresas.",
       "[0,1,1]"),
    eq("efecto maximo de la red", "0.5", "Dmnl",
       "SUPUESTO: cuánto puede subir la conversión cuando el otro lado de la red está completo.", "[0,2,0.1]"),
    eq("clientes de referencia de empresas", "30", "Cuenta",
       "SUPUESTO: empresas clientes con las que las instituciones ya sienten el efecto completo.", "[5,200,5]"),
    eq("clientes de referencia de instituciones", "100", "Cuenta",
       "SUPUESTO: instituciones clientes con las que las empresas ya sienten el efecto completo.", "[10,500,10]"),
    group("emision y valor", "Parámetros comunes de emisión, recompra, acompañamiento y precio."),
    eq("fraccion de clientes iniciales recurrentes", "0.3", "Dmnl",
       "SUPUESTO: clientes de 2026 que ya recompran (Polisalle y Uniandes volvieron a comprar en 2026).",
       "[0,1,0.05]"),
    eq("clientes por persona de expansion", "40", "Cuenta/Persona",
       "SUPUESTO: clientes que una persona de expansión acompaña bien.", "[5,200,5]"),
    eq("efecto maximo del acompanamiento", "1", "Dmnl",
       "SUPUESTO: cuánto sube la emisión de un cliente acompañado (1 = el doble).", "[0,3,0.1]"),
    eq("abandono anual sin acompanamiento", "0.35", "Dmnl",
       "SUPUESTO: fracción de clientes sin acompañar que deja de comprar en un año.", "[0,1,0.05]"),
    eq("reduccion maxima del abandono", "0.7", "Dmnl",
       "SUPUESTO: cuánto baja el abandono con acompañamiento completo.", "[0,1,0.05]"),
    eq("costo mensual por persona de expansion", "1500", "USD/(Persona*Month)",
       "SUPUESTO: costo de una persona de expansión, en USD.", "[500,8000,100]"),
    eq("cuota mensual de licencia", "250", "USD/(Cuenta*Month)",
       "DATO: la licencia anual de Blockchain Verify vale USD 3.000, USD 250 al mes.", "[0,2000,50]"),
    eq("comision de aliados", "0.25", "Dmnl", "SUPUESTO: fracción de la venta que se queda el aliado.",
       "[0,0.6,0.05]"),
    eq("meses por ano", "12", "Month", "Meses en un año."),
)

ECUACIONES = join(*[ecuaciones_frente(f) for f in FRENTES], GLOBALES)


# ---------------------------------------------------------------------------
# Diagrama: una vista con POK total y una vista por frente, todas con el mismo trazado
# ---------------------------------------------------------------------------
def vista_frente(f):
    k = f["k"]
    n = lambda base: f"{base} {k}"  # noqa: E731
    aux = {
        n("mercado alcanzable"): (110, 60), n("clientes iniciales"): (780, 60), n("negociaciones iniciales"): (480, 60),
        n("activar frente"): (290, 50), n("cuentas por comercial al mes"): (230, 120), n("leads de marketing"): (390, 110),
        n("referidos"): (330, 300), n("ciclo de venta"): (580, 110), n("conversion"): (690, 50),
        n("conversion efectiva"): (670, 120), n("meses para emitir el primer paquete"): (930, 110),
        n("abandono anual"): (930, 330), n("Clientes"): (930, 420), n("acompanamiento"): (1210, 420),
        n("personas de expansion"): (1210, 330), n("emision por cliente"): (1080, 520),
        n("emision base por cliente"): (1230, 520), n("emision"): (1230, 610), n("paquete inicial"): (780, 470),
        n("compras iniciales"): (680, 570), n("recompra"): (1000, 620),
        n("ingreso por credenciales"): (760, 660), n("precio por credencial"): (560, 640),
        n("ingreso por licencias"): (460, 730), n("fraccion con licencia"): (300, 700),
        n("fraccion vendida por aliados"): (460, 830), n("costo mensual del frente"): (330, 900),
        n("costo por comercial"): (120, 760), n("comerciales objetivo"): (330, 470),
        n("comerciales financiados"): (480, 520), n("comerciales asignados"): (170, 450),
        n("peso en la reinversion"): (560, 440), n("ingreso anual por cliente"): (1160, 820),
        n("ingreso anual por comercial"): (1160, 900),
    }
    if k in RED:
        aux[n("efecto de la red")] = (820, 140)
    sombras = {
        "alcance maximo mensual": (120, 300), "tasa de referidos": (250, 350), "activar referidos": (420, 350),
        "tiempo para retomar": (60, 400), "meses por ano": (1060, 400), "abandono anual sin acompanamiento": (1060, 300),
        "reduccion maxima del abandono": (800, 330), "clientes por persona de expansion": (1230, 240),
        "efecto maximo del acompanamiento": (1240, 700), "fraccion de clientes iniciales recurrentes": (1000, 40),
        "cuota mensual de licencia": (280, 780), "comision de aliados": (600, 860),
        "costo mensual por persona de expansion": (230, 960), "costo por cuenta de marketing": (420, 960),
        "presupuesto de reinversion": (480, 600), "suma de pesos de reinversion": (640, 500),
        "tiempo de contratacion": (90, 640),
    }
    if k in RED:
        sombras.update({"activar red Colombia": (940, 30), "efecto maximo de la red": (900, 60),
                        f"Clientes {RED[k][0]}": (1080, 60), RED[k][1]: (1080, 120)})
    return dict(
        titulo=f["vista"],
        stocks={n("Cuentas por abordar"): (160, 210), n("Cuentas en negociacion"): (480, 210),
                n("Clientes en primer paquete"): (780, 210), n("Clientes recurrentes"): (1080, 210),
                n("Cuentas en pausa"): (160, 400), n("Comerciales"): (220, 570),
                n("Ingreso acumulado"): (860, 760), n("Contribucion acumulada"): (860, 900)},
        flujos=[(n("abordaje"), n("Cuentas por abordar"), n("Cuentas en negociacion"), 320, 210, "above"),
                (n("ganadas"), n("Cuentas en negociacion"), n("Clientes en primer paquete"), 630, 210, "above"),
                (n("paso a recurrentes"), n("Clientes en primer paquete"), n("Clientes recurrentes"), 930, 210, "above"),
                (n("abandono en primer paquete"), n("Clientes en primer paquete"), (780, 340), 780, 280, "left", True),
                (n("abandono de recurrentes"), n("Clientes recurrentes"), (1080, 340), 1080, 280, "right", True),
                (n("perdidas"), n("Cuentas en negociacion"), n("Cuentas en pausa"), 480, 400, "below"),
                (n("retomadas"), n("Cuentas en pausa"), n("Cuentas por abordar"), 160, 305, "left", True),
                (n("ajuste del equipo"), (60, 570), n("Comerciales"), 140, 570, "below"),
                (n("ingreso POK"), (620, 760), n("Ingreso acumulado"), 740, 760, "above"),
                (n("contribucion del frente"), (620, 900), n("Contribucion acumulada"), 740, 900, "above")],
        aux=aux,
        sombras=sombras,
        bucles=[("R", 650, 300, "R1 referidos", True), ("B", 930, 260, "B abandono", False),
                ("R", 1150, 470, "acompañamiento", True)],
    )


def vista_total():
    sombras = {}
    for i, f in enumerate(FRENTES):
        k = f["k"]
        sombras[f"ingreso POK {k}"] = (110, 40 + 45 * i)
        sombras[f"costo mensual del frente {k}"] = (110, 320 + 45 * i)
        sombras[f"Clientes {k}"] = (110, 600 + 45 * i)
        sombras[f"Comerciales {k}"] = (110, 880 + 45 * i)
        sombras[f"emision {k}"] = (110, 1160 + 45 * i)
        sombras[f"peso en la reinversion {k}"] = (520, 960 + 45 * i)
    comunes = ["alcance maximo mensual", "tasa de referidos", "activar referidos", "tiempo para retomar",
               "tiempo de contratacion", "costo por cuenta de marketing", "activar red Colombia",
               "efecto maximo de la red", "clientes de referencia de empresas", "clientes de referencia de instituciones",
               "fraccion de clientes iniciales recurrentes", "clientes por persona de expansion", "efecto maximo del acompanamiento",
               "abandono anual sin acompanamiento", "reduccion maxima del abandono",
               "costo mensual por persona de expansion", "cuota mensual de licencia", "comision de aliados"]
    aux = {"ingreso anualizado POK": (420, 40), "meses por ano": (620, 40), "costo total de los frentes": (300, 430),
           "clientes totales": (300, 710), "comerciales totales": (300, 990), "emision total": (300, 1270),
           "suma de pesos de reinversion": (700, 1050), "ingreso percibido": (620, 700),
           "tiempo para percibir el ingreso": (820, 640), "fraccion reinvertida en equipo": (820, 760),
           "presupuesto de reinversion": (700, 840)}
    for i, n in enumerate(comunes):
        aux[n] = (1040 + 230 * (i % 2), 60 + 80 * (i // 2))
    return dict(
        titulo="1 POK total",
        stocks={"Ingreso acumulado POK": (560, 130), "Contribucion acumulada POK": (560, 520)},
        flujos=[("ingreso POK total", (300, 130), "Ingreso acumulado POK", 420, 130, "below"),
                ("contribucion total", (300, 520), "Contribucion acumulada POK", 420, 520, "below")],
        aux=aux,
        sombras=sombras,
        bucles=[("R", 540, 780, "R3 reinversión", True)],
    )


VISTAS = [vista_total()] + [vista_frente(f) for f in FRENTES]


# ---------------------------------------------------------------------------
# Utilidades del diagrama (las mismas del modelo del ecosistema de credenciales)
# ---------------------------------------------------------------------------
def _entradas(texto):
    """name -> (tipo, expresion, valor inicial) a partir del texto de ecuaciones."""
    res = {}
    for bloque in texto.split("|"):
        lineas = [l for l in bloque.split("\n") if l.strip() and not l.strip().startswith("*")]
        cuerpo = " ".join(l.strip() for l in lineas).split("~")[0].replace("\\ ", "")
        if "=" not in cuerpo:
            continue
        nombre, expr = cuerpo.split("=", 1)
        nombre, expr = nombre.strip(), expr.strip()
        if expr.startswith("INTEG"):
            interior = expr[expr.index("(") + 1:expr.rindex(")")]
            nivel, partes, actual = 0, [], ""
            for c in interior:
                if c == "," and nivel == 0:
                    partes.append(actual); actual = ""
                    continue
                nivel += c == "("; nivel -= c == ")"
                actual += c
            partes.append(actual)
            res[nombre] = ("stock", partes[0].strip(), partes[1].strip())
        else:
            res[nombre] = ("aux", expr, None)
    return res


def _patron(nombres):
    alts = "|".join(re.escape(n).replace(r"\ ", r"\s+") for n in sorted(nombres, key=len, reverse=True))
    return re.compile(r"(?<![\w])(" + alts + r")(?![\w])", re.IGNORECASE)


def _dependencias(expr, patron, canon):
    return list(dict.fromkeys(canon[m.group(1).lower()] for m in patron.finditer(expr)))


def _polaridades(ecs, patron, canon, valores):
    """Signo de d(destino)/d(origen) evaluando cada ecuacion con los valores de una corrida."""
    funcs = {"MIN": min, "MAX": max, "ZIDZ": lambda a, b: a / b if abs(b) > 1e-6 else 0.0,
             "SMOOTH": lambda x, t: x}
    pol = {}
    for destino, (tipo, expr, _) in ecs.items():
        if tipo != "aux":
            continue
        deps = _dependencias(expr, patron, canon)
        py = patron.sub(lambda m: f"V[{canon[m.group(1).lower()]!r}]", expr).replace("^", "**")
        for origen in deps:
            signos = set()
            for V in valores:
                try:
                    f0 = eval(py, dict(funcs), {"V": V})
                    W = dict(V); W[origen] = V[origen] * 1.0001 if V[origen] else 1e-4
                    f1 = eval(py, dict(funcs), {"V": W})
                except (ZeroDivisionError, OverflowError, ValueError):
                    continue
                if abs(f1 - f0) > 1e-12 * max(1.0, abs(f0)):
                    signos.add("+" if f1 > f0 else "-")
            if len(signos) == 1:
                pol[(origen, destino)] = signos.pop()
    return pol


def diagrama(valores=None):
    ecs = _entradas(ECUACIONES)
    canon = {n.lower(): n for n in ecs}
    patron = _patron(ecs)
    pol = _polaridades(ecs, patron, canon, valores) if valores else {}
    colocadas = {}
    vistas = []
    for v in VISTAS:
        s = Sketch(v["titulo"])
        orden = list(dict.fromkeys(list(v["stocks"]) + [f[0] for f in v["flujos"]] + list(v["aux"])))
        propias = set(orden)
        for n in orden:
            assert n in ecs, f"{n!r} no tiene ecuacion"
            assert n not in colocadas, f"{n!r} esta en dos vistas"
            colocadas[n] = v["titulo"]
        for n, (x, y) in v["stocks"].items():
            s.stock(n, x, y)
        for f in v["flujos"]:
            nombre, de, a, x, y, lado = f[:6]
            s.flow(nombre, de, a, x=x, y=y, vertical=len(f) > 6 and f[6], label_side=lado)
        for n, (x, y) in v["aux"].items():
            if n not in s.ids:
                s.aux(n, x, y)
        sombras = {}

        def origen(dep, destino):
            if dep in propias:
                return dep
            if dep not in sombras:
                if dep in v["sombras"]:
                    x, y = v["sombras"][dep]
                else:
                    dx, dy = s.pos[s.ids[destino]]
                    x, y = dx - 140, dy - 70 - 25 * len(sombras)
                s.shadow(dep, x, y)
                sombras[dep] = "~" + dep
            return sombras[dep]

        for n in orden:
            tipo, expr, ini = ecs[n]
            if tipo == "stock":
                for dep in _dependencias(ini, patron, canon):
                    s.link(origen(dep, n), n, init=True)
            else:
                for dep in _dependencias(expr, patron, canon):
                    if dep == n:
                        continue
                    s.link(origen(dep, n), n, pol.get((dep, n)))
        for b in v["bucles"]:
            s.loop(*b[:4], clockwise=b[4])
        vistas.append(s)
    faltan = set(ecs) - set(colocadas)
    assert not faltan, f"variables sin vista: {sorted(faltan)}"
    return vistas


def _valores_de_corrida():
    """Valores de todas las variables en varios instantes (para las polaridades)."""
    try:
        import warnings
        warnings.filterwarnings("ignore")
        import pysd
    except ImportError:
        print("PySD no disponible: el diagrama se genera sin polaridades")
        return None
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp()
    ruta = shutil.copy(SALIDA, tmp)
    nombres = list(_entradas(ECUACIONES))
    r = pysd.read_vensim(ruta).run(return_columns=nombres)
    return [{n: float(r.loc[t, n]) for n in nombres} for t in (0, 6, 12, 24, 36)]


# ---------------------------------------------------------------------------
# Configuración del tablero
# ---------------------------------------------------------------------------
def configuracion():
    corto = {"CO IES": "Colombia instituciones", "CO empresas": "Colombia empresas",
             "CO grandes": "Colombia cuentas grandes", "MX empresas": "México empresas",
             "NA IES": "Norteamérica instituciones", "Espana": "España"}
    graficos = [{"variable": "ingreso POK total", "titulo": "Ingreso mensual de POK", "unidad": "USD por mes"}]
    graficos += [{"variable": f"ingreso POK {f['k']}", "titulo": f"Ingreso mensual: {corto[f['k']]}",
                  "unidad": "USD por mes"} for f in FRENTES]
    graficos += [{"variable": "clientes totales", "titulo": "Clientes activos", "unidad": "cuentas"},
                 {"variable": "comerciales totales", "titulo": "Personas comerciales", "unidad": "personas"},
                 {"variable": "contribucion total", "titulo": "Contribución mensual de los frentes", "unidad": "USD por mes"},
                 {"variable": "emision total", "titulo": "Credenciales emitidas", "unidad": "credenciales por mes"}]
    tabla = ["ingreso anualizado POK", "Ingreso acumulado POK", "Contribucion acumulada POK", "clientes totales",
             "comerciales totales"]
    for f in FRENTES:
        k = f["k"]
        tabla += [f"Clientes {k}", f"Ingreso acumulado {k}", f"Contribucion acumulada {k}",
                  f"ingreso anual por comercial {k}"]
    bucles = {f"activar frente {f['k']}": {"codigo": f"F{i + 1}", "nombre": f"Frente {corto[f['k']]}",
                                           "descripcion": f"{f['titulo']}: el equipo busca cuentas nuevas en este frente."}
              for i, f in enumerate(FRENTES)}
    bucles["activar referidos"] = {"codigo": "R1", "nombre": "Referidos",
                                   "descripcion": "Cada cliente trae nuevas cuentas a negociación en su frente."}
    bucles["activar red Colombia"] = {"codigo": "R2", "nombre": "Red de Colombia",
                                      "descripcion": "Empresas que piden la credencial suben la conversión de las "
                                                     "instituciones, y al revés."}
    grupos = {f["grupo"]: corto[f["k"]] for f in FRENTES}
    grupos.update({"pok total": "POK total y reinversión", "comercial": "Comercial (común)",
                   "red colombia": "Red de Colombia", "emision y valor": "Emisión, recompra y precio (común)"})
    return {
        "titulo": "Growth multimercado de POK",
        "antetitulo": "Modelo de dinámica de sistemas · hipótesis v0.2 · punto de partida con HubSpot y ventas "
                      "confirmadas al 5-dic-2026 · enero de 2027 a diciembre de 2029",
        "bajada": "Colombia instituciones, empresas y cuentas grandes, México empresas, Norteamérica instituciones hispanas y España, "
                  "con la misma estructura: cuentas que se abordan, negociaciones, clientes que emiten y vuelven a "
                  "comprar, equipo comercial e ingreso que se queda POK. Los puntos de partida de Colombia vienen de "
                  "HubSpot y del reporte de ventas confirmadas; los demás frentes son supuestos para corregir con datos.",
        "horizontes": [12, 24, 36],
        "kpis": [{"variable": "ingreso anualizado POK", "etiqueta": "Ritmo anual de ingreso de POK"},
                 {"variable": "Ingreso acumulado POK", "etiqueta": "Ingreso acumulado de POK"},
                 {"variable": "clientes totales", "etiqueta": "Clientes activos"},
                 {"variable": "Contribucion acumulada POK", "etiqueta": "Contribución acumulada"}],
        "graficos": graficos,
        "metricas_aporte": [{"variable": "Ingreso acumulado POK", "etiqueta": "ingreso acumulado de POK"},
                            {"variable": "clientes totales", "etiqueta": "clientes activos"},
                            {"variable": "Contribucion acumulada POK", "etiqueta": "contribución acumulada"}],
        "bucles": bucles,
        "grupos": grupos,
        "tabla": tabla,
        "pie": "Motor propio que lee el .mdl de Vensim e integra con Euler, verificado contra PySD. Fuente del modelo: "
               "modelos/growth_multimercado/generar_modelo.py.",
    }


def main():
    args = dict(final=36, step=0.125, unit="Month", first_var="ingreso POK total",
                extra_units=UNIDADES, saveper="1")
    build(SALIDA, ECUACIONES, diagrama(), **args)          # 1.ª pasada: sin polaridades
    valores = _valores_de_corrida()
    if valores:
        build(SALIDA, ECUACIONES, diagrama(valores), **args)  # 2.ª pasada: con polaridades
    with open(CONFIG, "w", encoding="utf-8") as fh:
        json.dump(configuracion(), fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("escrito", SALIDA, "y", CONFIG)


if __name__ == "__main__":
    main()
