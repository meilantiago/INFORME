# Recortes posibles para llegar a 12 páginas

## Extensión actual (estimada)

No hay LaTeX local, así que la cuenta es aproximada: unas 520 palabras por página, más la altura real de cada figura y cada tabla. Conviene confirmarla con el PDF de Overleaf.

| Sección | Páginas |
|---|---|
| Título, Resumen y Referencias | ~1,3 |
| 1. Introducción | 4,7 |
| 2. Desarrollo experimental | 4,0 |
| 3. Resultados | 7,3 |
| 4. Conclusiones | 1,7 |
| Apéndice (3 figuras) | ~2 |
| **Total** | **~21** (~19 sin el apéndice) |

Hay que sacar entre 7 y 9 páginas, según si el apéndice cuenta o no para el límite.

## Recortes que no pierden contenido

Son repeticiones, o texto que ya está dicho en otra sección.

| # | Dónde | Qué | Ahorro |
|---|---|---|---|
| 1 | 2.3 Mediciones con el encoder | El barrido se describe en 2.3 y otra vez en 3.1. Se deja en 2.3 una oración y la definición del error queda en 3.1. | 0,2 |
| 2 | 3.3 Posición del carro | El párrafo de la reconstrucción de fase repite 1.4 y 2.4. Se pasa a 2.4 en dos oraciones. | 0,3 |
| 3 | 2.4 Medición en el INTI | La limitación del medidor se repite en Conclusiones. En 2.4 queda el dato (0,17 s por lectura) y en Conclusiones su consecuencia. | 0,2 |
| 4 | 3.6, último párrafo | Las causas de la variación de escala (coseno, husillo, Abbe, tope) se repiten en Conclusiones. Quedan en 3.6, y en Conclusiones solo se nombran. | 0,3 |
| 5 | Fin de Resultados | El párrafo "En síntesis" repite la frase clave de Conclusiones. Se elimina. | 0,15 |
| 6 | Conclusiones | Los párrafos de encoder y lazo repiten números de Resultados. Se condensan en uno y la sección baja de 900 a ~550 palabras. | 0,7 |
| | | **Subtotal** | **~1,9** |

## Recortes que pierden detalle secundario

| # | Dónde | Qué se pierde | Ahorro |
|---|---|---|---|
| 7 | 1.3 Simulación | La figura del ángulo del campo (`sim_angulo_campo`). El R² = 1,0000 y la comparación N35/N52 quedan en el texto. | 0,4 |
| 8 | 1.3 Simulación | El párrafo de las primeras limitaciones (onda cuadrada a media altura, B_y, armónicos) se reduce a una oración. | 0,25 |
| 9 | 1.2 Encoder | El detalle físico de la AMR (puentes de Wheatstone a 45°) se reduce a una oración. | 0,15 |
| 10 | 1.4 Michelson | El párrafo de errores (coseno, Abbe, índice del aire) queda en una oración; se retoman en 3.6. | 0,2 |
| 11 | 2.1 Eje y sensor | La historia del primer montaje con la placa paralela queda en una oración: el resultado es la orientación final. | 0,15 |
| 12 | 2.2 Firmware | El párrafo de telemetría (28 bytes, 1 kHz, 3 % de pérdida) queda en una oración. | 0,15 |
| 13 | 2.2 Firmware | La calibración y el lazo se condensan (719 → ~450 palabras). Se pierde el detalle del rechazo de la calibración, el cogging y el corte de seguridad; el diagrama del lazo queda. | 0,5 |
| 14 | 3.1 Encoder | El párrafo del corrimiento ida/vuelta por el atraso del rotor queda en dos oraciones. | 0,2 |
| 15 | 3.5 Paso a paso | El párrafo de las correlaciones queda en una oración: "no se correlacionan con el error ni con el desvío del encoder". | 0,15 |
| 16 | 3.6 Comparación | Sale la oración de las otras diecinueve secuencias. El párrafo de A se acorta, porque su figura está en el apéndice. | 0,4 |
| 17 | Figuras | Las figuras de dos paneles pasan de 2,7–2,8 a 2,4 pulgadas de alto. | 0,3 |
| | | **Subtotal** | **~3,2** |

## Si todavía no alcanza

| # | Qué | Ahorro | Costo |
|---|---|---|---|
| 18 | Sacar la figura F del apéndice y dejar solo su descripción en 3.6 | 0,6 | Se pierde la evidencia visual de que la escala depende de la posición |
| 19 | Sacar la figura B del apéndice | 0,6 | El juego de ~120 nm queda solo en el cuadro |

Con los recortes 1 a 17 se ahorran unas 5 páginas, así que se llega a unas 14 sin apéndice. Para entrar en 12 hace falta además que el apéndice no cuente o que salgan las figuras 18 y 19, o bien que la cuenta real de Overleaf dé menos de lo estimado.
