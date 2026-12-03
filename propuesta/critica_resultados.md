# Crítica de la sección Resultados y propuesta

La propuesta completa está en `resultados_propuesta.tex`. Reemplaza a `informe/secciones/resultados.tex` sin tocar nada más: mantiene todas las etiquetas (`sec:res_*`, `fig:res_*`, `tab:modelo`, `eq:modelo_xi`), usa las mismas tres figuras y agrega una tabla (`tab:secuencias`). El original no se modificó.

## 1. Las secuencias se mezclan (no es cosa tuya)

El texto actual llama a las mismas cinco secuencias de muchas maneras distintas, y no les da nombre hasta tarde:

| Secuencia (archivo) | Cómo aparece en el texto actual |
|---|---|
| 1 nm, 3 mm (`151218`) | "secuencia de 1 nm", "la de la Figura 5(a)" |
| ida y vuelta 1 mm, 2 s (`145336`) | "ida y vuelta de 1 µm con pasos de 20 nm" en 3.2, "secuencia I" recién en 3.4 |
| repetición a 1 mm (`145942`) | "secuencia II", solo en la tabla y en un párrafo |
| ida y vuelta 2 mm, 4 s (`150447`) | "otra ida y vuelta, con 4 s de espera" en 3.2, "secuencia III" en 3.4 |
| 1000 pasos desde el origen (`114236`) | "desde el origen", "origen" en la tabla |
| B, C, D y E juntas | "las cuatro secuencias anteriores" (pero antes se habían nombrado cinco) |

Además, una misma secuencia aparece en subsecciones separadas. La de 1 nm se analiza con el encoder en 3.2 y con el interferómetro recién en 3.5, con dos subsecciones en el medio. La I aparece en 3.2, 3.4 y 3.5.

**Propuesta.** Agregar una tabla de secuencias al comienzo de 3.2, con letras A a E (posición, paso, puntos, recorrido, espera, duración y en qué figuras aparece cada una), y desde ahí nombrarlas siempre por su letra. Las letras siguen el orden en que aparecen y agrupan las tres idas y vueltas (B, C y D). La tabla del modelo queda con B, C y D, y la pendiente de E pasa al texto, en lugar de ser una fila con nota al pie que mezcla dos análisis distintos.

## 2. Orden de las subsecciones

El orden actual va del encoder (3.2) al método del interferómetro (3.3), al ajuste global (3.4) y por último al paso a paso (3.5). Propongo invertir las dos últimas y pasar de lo local a lo global:

1. Caracterización del encoder (igual, más corta).
2. Error de seguimiento según el encoder (A, B y D, más el efecto de la espera).
3. Posición del carro según el interferómetro (reconstrucción, ruido y deriva).
4. **Avance del carro paso a paso** (A con el interferómetro e histograma de B a E).
5. **Escala, deriva e histéresis** (E y B en la figura, modelo para B, C y D).

Así, la secuencia A con el interferómetro queda inmediatamente después de A con el encoder (solo la separa la subsección corta de ruido y deriva). La pregunta "¿el carro sigue cada paso?" se contesta antes que "¿lo sigue en promedio?", que es justamente la conclusión ("solo lo acompaña en promedio"). El orden de las figuras queda encoder, paso a paso, interferómetro.

## 3. Estilo

- **Densidad de números.** Hay oraciones con cinco o seis valores. Sus informes anteriores siguen la figura ("En la Figura X se muestra…", "Se observa que…") y citan pocos números por párrafo. Saqué los que no sostienen ninguna conclusión: las 13 000 muestras y los 1,2 ms del barrido (eso es método y ya está en 2.3), la modulación de 5 a 18°, el desplazamiento de 1,34 a 1,44° de motor y los 0,52 nm de diferencia por paso.
- **Interpretación mezclada con la observación.** En 3.2 la explicación del sobrepaso por la integral aparece en medio de los números. En 3.4 la deducción del modelo de deriva (pendientes s ± d/v) interrumpe la descripción de la figura. La propuesta respeta la regla de ustedes: figura, comportamiento esperado, observado y recién después la interpretación. La deducción de s ± d/v queda condensada en una oración.
- **3.3 arranca con método.** La reconstrucción de fase repite lo de 1.4 y 2.4. La dejé corta porque solo se cambia esta sección. Si después recortan, conviene mover ese párrafo a 2.4.

## 4. Resultados que el texto no aprovecha

- ~~B y C son la misma secuencia en el mismo lugar~~ **Corregido después:** B y C están desplazadas 0,6 µm y solo comparten 0,36 µm de recorrido. La secuencia F (121631, una hora) muestra que la escala varía con la posición y se repite entre ida y vuelta, así que la diferencia entre B y C no prueba que la escala sea aleatoria.
- **D no tiene histéresis** (h = −2 ± 7 nm), mientras que B y C tienen unos 120 nm. El texto actual no lo comenta. La propuesta lo dice sin interpretarlo de más.
- **Los saltos de A no pueden ser deriva.** Entre dos lecturas consecutivas (0,45 s) la potencia cambia hasta 5,2 µW, es decir más de 23 nm, contra menos de 1 nm de deriva en ese lapso. Esto refuerza el argumento del deslizamiento intermitente.
- **La deriva acumulada en A es grande.** A dura 53 s, de modo que acumula unos 80 nm de deriva sobre 120 nm de recorrido. La pendiente media del panel (a), con su r = 0,84, no sirve para estimar la escala, y conviene decirlo antes de que lo pregunte un evaluador.

## 5. Errores e inconsistencias a corregir

- **Campo débil.** El texto dice "menos del 0,2 %", pero un barrido dio 14 de 6673 muestras, o sea 0,21 %. En la propuesta queda "el 0,1 y el 0,2 %".
- **Deriva en reposo.** El texto dice 1,4 nm/s y "17 nm en 10 s", pero el script imprime ~1,5 nm/s y no imprime los 17 nm. Usé 1,5 nm/s. Revisen cuál quieren y que el script imprima el valor que se cita.
- **Figura 5(a).** Muestra solo los primeros 40 de los 121 pasos, en sentido hacia el origen, y el epígrafe no lo aclara. Ya está corregido en la propuesta.
- **"Oscilar en unos ±30 nm"** (secuencia E, últimos 2 µm). El script no lo imprime. En los datos, el error en ese tramo va de −16 a +32 nm (percentiles 5 y 95), por eso puse "hasta unos 30 nm".
- **La espera "es la variable que más pesa".** Esto choca con la secuencia A, que con 0,3 s logra 0,33 nm RMS. La propuesta aclara que la espera necesaria depende también del paso y del lugar.

## 6. Extensión

La propuesta tiene unas 3100 palabras de fuente contra 3350 del original, y suma una tabla. No es el recorte grande que hace falta para llegar a 12 páginas, porque lo dejaron para el final. Los candidatos dentro de Resultados serían el párrafo de correlaciones de rangos (alcanza con una oración), la discusión de coseno, paso del husillo y dilatación (una oración), y el párrafo final de síntesis, que va a repetirse en Conclusiones.

## 7. Opcional (requiere tocar el script, no lo hice)

Agregar la letra al título de cada panel en `fig_resultados.py` (por ejemplo "A: pasos de 1 nm, a 3 mm") para que la figura y la tabla de secuencias se lean juntas. Solo cambia texto en tres figuras existentes y no agrega ninguna.
