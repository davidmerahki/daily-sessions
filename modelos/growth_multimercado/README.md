# Growth multimercado de POK

Modelo de dinámica de sistemas del growth de POK en cinco frentes, de enero de 2027 a diciembre de 2029: Colombia instituciones, Colombia empresas, México empresas, Norteamérica instituciones hispanas y España. Simulador interactivo: [Growth multimercado de POK](https://claude.ai/artifact/8xqUc2rLY8gt7FJqmYgnhq). El contexto de negocio y los datos de partida están en [CONTEXTO.md](CONTEXTO.md).

## Archivos

| Archivo | Qué es |
|---|---|
| `generar_modelo.py` | Fuente de verdad: parámetros por frente, ecuaciones, diagrama y configuración del tablero |
| `growth_multimercado.mdl` | Modelo de Vensim generado (295 variables, 6 vistas) |
| `tablero_config.json` | Títulos, gráficos, tabla e interruptores del tablero |
| `tablero.html` | Simulador autocontenido (lienzo y tablero), armado con `simulador/construir_tablero.py` |
| `analisis_palancas.py` | Experimentos con PySD; escribe `resultados.json` |

## Estructura de cada frente

Los cinco frentes tienen la misma estructura; cambian sus parámetros.

1. **Cuentas:** por abordar → en negociación → clientes. Las negociaciones perdidas pasan a pausa y se retoman a los 6 meses.
2. **Entrada a negociación:** personas comerciales × cuentas por persona al mes, más leads que llegan solos, más referidos de clientes. Hay un tope mensual sobre las cuentas disponibles.
3. **Clientes:** primero están en su primer paquete. Cuando lo emiten pasan a recurrentes, que compran lo que emiten. Un cliente acompañado emite más, termina antes su primer paquete y se va menos.
4. **Ingreso de POK:** primera compra + recompra (credenciales × precio) + licencias y add-ons, menos la comisión de los aliados.
5. **Equipo:** comerciales asignados más los que paga la reinversión del ingreso. El costo del frente incluye comerciales, expansión y marketing.

Bucles: R1 referidos, R2 red de Colombia (empresas e instituciones se suben la conversión entre sí), R3 reinversión del ingreso en equipo, el bucle de acompañamiento (más emisión, más recompra, menos abandono) y los de balance del mercado que se agota y del abandono.

## Datos y supuestos

| Parámetro | CO instituciones | CO empresas | MX empresas | NA instituciones | España |
|---|---|---|---|---|---|
| Clientes iniciales | 6 (dato) | 3 (dato) | 0 | 1 (dato) | 0 |
| Negociaciones activas | 50 (dato) | 8 (dato) | 0 | 1 (dato) | 5 (dato) |
| Personas comerciales | 1,5 | 0,75 | 0,25 | 0,25 | 0,25 |
| Cuentas nuevas por persona al mes | 4 | 3 | 3 | 3 | 3 |
| Ciclo de venta (meses) | 9,8 (dato) | 6 | 6 | 9 | 9 |
| Conversión | 15 % (dato) | 30 % (dato aproximado) | 20 % | 20 % | 20 % |
| Primer paquete (credenciales) | 1.000 | 1.500 | 1.500 | 1.000 | 1.000 |
| Precio por credencial (USD) | 1,0 | 1,0 | 1,2 | 1,5 | 1,5 |
| Emisión por cliente al mes, sin acompañar | 60 | 100 | 100 | 60 | 60 |
| Clientes con licencia o add-on | 5 % | 15 % | 10 % | 10 % | 10 % |
| Ventas por aliados | 20 % | 10 % | 30 % | 30 % | 30 % |
| Costo de una persona comercial al mes (USD) | 1.500 | 1.500 | 2.500 | 4.000 | 3.500 |

Comunes: mercado alcanzable 1.000 / 300 / 500 / 600 / 400 cuentas; abandono anual sin acompañamiento 35 % (baja hasta 70 % con acompañamiento completo); una persona de expansión acompaña 40 clientes y duplica su emisión; licencia de USD 250 al mes; comisión de aliados 25 %. Todo lo que no dice dato es un supuesto para reemplazar.

## Resultados con los supuestos actuales

Base (el equipo de hoy repartido en los cinco frentes): ingreso de POK de USD 40.300 en 2027, USD 63.100 en 2028 y USD 81.000 en 2029; ritmo anual de USD 89.000 en diciembre de 2029; 60 clientes; contribución acumulada de USD -43.400.

**Una persona más en cada frente, a 36 meses:**

| Frente | Persona comercial: ingreso | Persona comercial: contribución | Persona de expansión: contribución |
|---|---|---|---|
| Colombia instituciones | +26.100 | -27.900 | -28.000 |
| Colombia empresas | +77.900 | +23.900 (se paga en el mes 23) | -1.000 |
| México empresas | +44.900 | -45.100 | -47.200 |
| Norteamérica instituciones | +32.800 | -111.200 | -46.000 |
| España | +32.800 | -93.200 | -47.500 |

Para que una persona comercial se pague en 36 meses, el precio por credencial (o el ticket) tendría que ser 2,3 veces el actual en Colombia instituciones, 2,1 veces en México empresas, 4,9 veces en Norteamérica y 4,3 veces en España.

**Palancas que más mueven el ingreso acumulado** (cada una un 30 % abajo y arriba): precio por credencial en Colombia instituciones (±22.000), conversión en Colombia empresas (±21.500), conversión en Colombia instituciones (±17.700), cuentas por persona en Colombia empresas (±17.700), precio en Colombia empresas (±16.700) y emisión por cliente en Colombia instituciones (-14.300 / +15.500).

**Escenarios (36 meses):**

| Escenario | Ingreso acumulado | Ritmo anual dic-2029 | Contribución acumulada | Clientes |
|---|---|---|---|---|
| Base | 184.300 | 89.000 | -43.400 | 60 |
| Colombia primero (+1 comercial en empresas, 1,5 personas de expansión) | 352.400 | 193.100 | +3.200 | 102 |
| Valor por cliente (acompañamiento, licencias, menos comisión) | 312.700 | 177.800 | +17.500 | 76 |
| Abrir afuera con comerciales (+1 en México, Norteamérica y España) | 294.900 | 150.000 | -292.800 | 95 |
| Afuera con aliados (sin comerciales propios, una cuenta al mes por aliados) | 185.600 | 90.100 | +31.700 | 63 |
| Crecimiento financiado (40 % del ingreso a equipo) | 229.600 | 129.400 | -69.300 | 80 |
| Colombia primero con valor por cliente | 419.200 | 235.300 | +70.000 | 102 |
| Colombia primero con valor por cliente y afuera con aliados | 420.500 | 236.400 | +145.100 | 105 |

Lecturas, válidas solo con estos supuestos:

1. Colombia empresas es el único frente donde una persona comercial se paga sola en tres años: ticket más alto, ciclo más corto, mejor conversión y más licencias.
2. En Colombia instituciones, más vendedores no pagan con un ticket de USD 1.000 y 15 % de conversión. Lo que paga es el valor por cuenta: precio, paquete, emisión y licencias.
3. Afuera conviene entrar con aliados y no con comerciales propios, salvo que el ticket sea dos a cinco veces mayor.
4. Reinvertir el ingreso en equipo solo suma si el equipo va a frentes con economía positiva.

## Cómo modificar el modelo

```bash
python generar_modelo.py                       # escribe el .mdl y tablero_config.json
python analisis_palancas.py                    # experimentos -> resultados.json
python ../../simulador/construir_tablero.py .  # arma tablero.html
python ../../simulador/pruebas/verificar_contra_pysd.py growth_multimercado.mdl
```

El motor JavaScript del simulador da los mismos resultados que PySD 3.15 en las 299 variables y 8 escenarios (diferencia relativa máxima 0), y el `.mdl` pasa la prueba de ida y vuelta del lienzo sin cambios.
