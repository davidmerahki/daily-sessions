# Growth multimercado de POK

Modelo de dinámica de sistemas del growth de POK de enero de 2027 a diciembre de 2029. Cubre cinco frentes: Colombia instituciones, Colombia empresas, México empresas, Norteamérica instituciones hispanas y España. Las cuentas grandes de Colombia van como un segmento aparte: cajas de compensación, EPS, universidades de más de 20.000 estudiantes, SENA, gremios y cámaras.

- Simulador interactivo: [Growth multimercado de POK](https://claude.ai/artifact/8xqUc2rLY8gt7FJqmYgnhq).
- Estrategia: [Estrategia de growth POK 2027 en cinco frentes](https://claude.ai/artifact/YGnN6ERLKYQcWcyYSAn22X).
- Contexto de negocio, datos de partida y competencia: [CONTEXTO.md](CONTEXTO.md).

## Archivos

| Archivo | Qué es |
|---|---|
| `generar_modelo.py` | Fuente de verdad: parámetros por frente, ecuaciones, diagrama y configuración del tablero |
| `growth_multimercado.mdl` | Modelo de Vensim generado (351 variables, 7 vistas) |
| `tablero_config.json` | Títulos, gráficos, tabla e interruptores del tablero |
| `tablero.html` | Simulador autocontenido (lienzo y tablero), armado con `simulador/construir_tablero.py` |
| `analisis_palancas.py` | Experimentos con PySD; escribe `resultados.json` |

## Estructura de cada frente

Los cinco frentes y el segmento de cuentas grandes tienen la misma estructura; cambian sus parámetros.

1. **Cuentas:** por abordar → en negociación → clientes. Las negociaciones perdidas pasan a pausa y se retoman a los 6 meses.
2. **Entrada a negociación:** personas comerciales × cuentas por persona al mes, más leads que llegan solos, más referidos de clientes. Hay un tope mensual sobre las cuentas disponibles.
3. **Clientes:** primero están en su primer paquete. Cuando lo emiten pasan a recurrentes, que compran lo que emiten. Un cliente acompañado emite más, termina antes su primer paquete y se va menos.
4. **Ingreso de POK:** primera compra + recompra (credenciales × precio) + licencias y add-ons, menos la comisión de los aliados.
5. **Equipo:** comerciales asignados más los que paga la reinversión del ingreso. El costo del frente incluye comerciales, expansión y marketing.

Bucles:
- R1, referidos.
- R2, red de Colombia: empresas e instituciones se suben la conversión entre sí.
- R3, reinversión del ingreso en equipo.
- El bucle de acompañamiento: más emisión, más recompra y menos abandono.
- Los bucles de balance: el mercado que se agota y el abandono.

## Datos y supuestos

| Parámetro | CO instituciones | CO empresas | CO cuentas grandes | MX empresas | NA instituciones | España |
|---|---|---|---|---|---|---|
| Clientes iniciales | 6 (dato) | 2 (dato) | 1, Comfandi (dato) | 0 | 1 (dato) | 0 |
| Negociaciones activas | 47 (dato) | 7 (dato) | 4: UNAD, Nueva EPS, UNAL nacional, Univalle (dato) | 0 | 1 (dato) | 5 (dato) |
| Personas comerciales | 1,5 | 0,5 | 0,25 | 0,25 | 0,25 | 0,25 |
| Cuentas nuevas por persona al mes | 4 | 3 | 2 | 3 | 3 | 3 |
| Ciclo de venta (meses) | 9,8 (dato) | 6 | 9 | 6 | 9 | 9 |
| Conversión | 15 % (dato) | 30 % (dato aproximado) | 20 % | 20 % | 20 % | 20 % |
| Primer paquete (credenciales) | 1.000 | 1.500 | 25.000 | 1.500 | 1.000 | 1.000 |
| Precio por credencial (USD) | 1,0 | 1,0 | 1,0 | 1,2 | 1,5 | 1,5 |
| Emisión por cliente al mes, sin acompañar | 60 | 100 | 1.000 | 100 | 60 | 60 |
| Clientes con licencia o add-on | 5 % | 15 % | 30 % | 10 % | 10 % | 10 % |
| Ventas por aliados | 20 % | 10 % | 0 % | 30 % | 30 % | 30 % |
| Costo de una persona comercial al mes (USD) | 1.500 | 1.500 | 2.000 | 2.500 | 4.000 | 3.500 |

Parámetros comunes:
- Mercado alcanzable: 1.000 / 300 / 150 / 500 / 600 / 400 cuentas.
- Abandono anual sin acompañamiento: 35 %. Con acompañamiento completo baja un 70 %, a 10,5 %.
- Una persona de expansión acompaña a 40 clientes y duplica su emisión.
- Licencia: USD 250 al mes. Comisión de aliados: 25 %.

Todo lo que no dice dato es un supuesto para reemplazar. El supuesto que más pesa es la primera compra de USD 25.000 de las cuentas grandes. La única venta real de ese tamaño es Comfandi (USD 9.250); Nueva EPS (USD 40.000) y UNAD (USD 70.000) están cotizadas.

## Resultados con los supuestos actuales

**Escenarios.** Cifras en USD; las de tres años cubren de 2027 a 2029.

| Escenario | Ventas 2027 | Ritmo anual dic-2027 | Contribución 2027 | Ventas 3 años | Contribución 3 años | Clientes dic-2029 |
|---|---|---|---|---|---|---|
| Base (el equipo de hoy) | 70.500 | 84.800 | −6.900 | 282.400 | +50.200 | 55 |
| Colombia primero (+1 comercial en empresas, 1,5 personas de expansión) | 87.400 | 119.900 | −30.500 | 445.300 | +91.600 | 97 |
| Valor por cliente (acompañamiento, licencias, menos comisión) | 81.800 | 105.400 | −18.100 | 387.400 | +87.700 | 68 |
| Afuera con comerciales (+1 en México, Norteamérica y España) | 87.800 | 115.000 | −109.600 | 393.000 | −199.200 | 90 |
| Afuera con aliados | 70.400 | 85.100 | +17.600 | 283.700 | +125.300 | 58 |
| Crecimiento financiado (40 % del ingreso a equipo) | 84.400 | 119.000 | −13.400 | 489.100 | +108.200 | 89 |
| Colombia primero y valor por cliente | 95.600 | 133.400 | −22.300 | 506.100 | +152.400 | 97 |
| Plan anterior: Colombia primero, valor por cliente y aliados afuera | 95.500 | 133.600 | +2.200 | 507.400 | +227.500 | 100 |
| Cuentas grandes (2 personas, 2,5 cuentas nuevas al mes cada una, 25 %, 7,5 meses) | 276.600 | 437.200 | +148.200 | 1.615.500 | +1.230.300 | 84 |
| **Meta 300k: plan anterior + cuentas grandes** | **301.600** | **486.000** | **+157.300** | **1.840.500** | **+1.407.600** | **129** |
| Todo junto (sin cuentas grandes, con comerciales afuera y reinversión) | 131.600 | 214.900 | −134.000 | 1.018.400 | +12.200 | 196 |

Los números a tres años de los escenarios con cuentas grandes suponen que siguen entrando al ritmo de 2027 hasta 2029: son el techo del modelo, no un plan.

**Meta de USD 300.000 en 2027:**
- **De dónde sale:** cuentas grandes, unos 241.000 (8 ganadas de 60 abordadas); Colombia empresas, 29.600; Colombia instituciones, 24.400; afuera, 6.400.
- **Cómo se acumula en el año:** 35.700 a marzo, 101.200 a junio, 190.700 a septiembre y 301.600 a diciembre.
- **Si falla un supuesto:**
  - Ticket de 15.000 en vez de 25.000: 228.400.
  - Conversión de 20 %: 255.900.
  - Ciclo de 9 meses: 277.200.
  - 2 cuentas nuevas por persona al mes: 260.900.
  - Una sola persona en cuentas grandes: 199.900.
  - Todo junto: 127.100.

**Una persona más en cada frente, a 36 meses:**

| Frente | Persona comercial: ingreso | Persona comercial: contribución | Persona de expansión: contribución |
|---|---|---|---|
| Colombia cuentas grandes | +317.400 | +245.400 (se paga en el mes 5) | +27.000 (mes 24) |
| Colombia empresas | +78.300 | +24.300 (mes 23) | −17.000 |
| Colombia instituciones | +24.300 | −29.700 | −30.100 |
| México empresas | +44.900 | −45.100 | −47.200 |
| Norteamérica instituciones | +32.800 | −111.200 | −46.000 |
| España | +32.800 | −93.200 | −47.500 |

**Palancas que más mueven el ingreso acumulado.** Cada una se movió un 30 % abajo y arriba, desde una base de USD 282.400:
- Las cuatro primeras son de cuentas grandes: precio, conversión, cuentas por persona y primer paquete.
- Siguen el precio y la conversión en Colombia instituciones y la conversión en Colombia empresas.
- La primera palanca de afuera, la conversión en México, está en el puesto 22.

## Cómo modificar el modelo

```bash
python generar_modelo.py                       # escribe el .mdl y tablero_config.json
python analisis_palancas.py                    # experimentos -> resultados.json
python ../../simulador/construir_tablero.py .  # arma tablero.html
python ../../simulador/pruebas/verificar_contra_pysd.py growth_multimercado.mdl
node ../../simulador/pruebas/ida_y_vuelta.js growth_multimercado.mdl
```

El motor JavaScript del simulador da los mismos resultados que PySD 3.15: probamos 351 variables y 9 escenarios, con diferencia relativa máxima 0. El `.mdl` pasa sin cambios la prueba de ida y vuelta del lienzo.
