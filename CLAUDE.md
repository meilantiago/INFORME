# Informe de Laboratorio 6: eje de posicionamiento uMachining

Contexto para retomar la redacción del informe en otra sesión. Se actualiza al final de cada etapa.

## Qué es

Informe de Laboratorio 6 (2do cuatrimestre 2026, FCEN-UBA) de Francisco Maresca y Tiago Meilán. Lugar de trabajo: Laboratorio de Láseres, INS-UNSAM. Director Gastón Corthey, codirector Martín A. Gambarotta. Proyecto: eje lineal de posicionamiento para micromaquinado láser, con motor paso a paso operado como servo y encoder magnético MT6835 que lee una rueda de 60 imanes. El eje del informe es mostrar que el encoder resuelve pasos de 10 nm (y 1 nm) y contrastarlo con un interferómetro de Michelson medido en el INTI el 27/11/2026.

## Reglas de redacción (pedidas por los autores)

- Formato y tono de sus informes anteriores (`documentos/Informes anteriores/`): Resumen, 1. Introducción, 2. Desarrollo experimental, 3. Resultados, 4. Conclusiones, Apéndice, Referencias. Voz impersonal ("se midió").
- Siempre en prosa. Nada de viñetas innecesarias, ni títulos en negrita dentro de una subsección (`\paragraph`): los párrafos se enlazan con conectores ("en cuanto a", "por su parte", "por último").
- No es una revisión histórica del cuaderno: nada de "el martes 13/10…". Organizar por tema.
- Extensión 10 a 12 páginas, nunca más de 12.
- Si la documentación contradice al firmware, manda el firmware final. No se cambia código, se escribe según él.
- Al analizar datos: primero describir qué muestra la figura, después el comportamiento esperado, después el observado, y recién al final ajustes e interpretación.
- No marcar qué partes son "heredadas" de MicroManipulatorStepper. Alcanza con citarlo como base del firmware.
- Interferómetro: escribir como hecho que es un Michelson con láser de He-Ne de 633 nm (316 nm por franja). No aludir a datos faltantes ni a "suposiciones" sobre su configuración. Los autores van a pasar el esquema óptico más adelante.
- Todas las figuras con el mismo estilo (ver abajo). No pegar capturas del cuaderno.
- No agregar figuras de más: la de deriva (`res_deriva`) se sacó a pedido. Consultar antes de sumar figuras.
- Esquema de Resultados pedido por los autores: el mismo análisis (encoder: comandada vs. leída y e_t; después el interferómetro) para todas las secuencias; en el cuerpo se muestran solo las figuras de la mejor (D, `SEC_PRINCIPAL` en `fig_resultados.py`) con esperado → observado → interpretación; después un cuadro con el resultado de todas y la explicación de las diferencias; las figuras relevantes de otras secuencias van al Apéndice, una secuencia por figura.

## Fuentes

- Cuaderno: Google Doc `1NNWYfvqw_HvsPFf9GOTmQyLLtCRQHFqaGfbWwRclAc0` (copia local `documentos/Cuaderno de laboratorio - Maresca Meilan.docx`, mismo contenido). No tiene entradas del 20/10, 23/10 ni de la visita al INTI.
- Consigna del proyecto: `documentos/Lab6-7_eje-X_micromaquinado_1 eje.md-1.pdf`.
- Repositorio: `github.com/meilantiago/uMachining` (privado, leer con `gh`). Rama final `Firmware-para-usuarios` (huérfana, 24/11), con `firmware/src` idéntico a `INTI-VAMO-ARRIBA` (versión del 17/11). Las otras ramas tienen la documentación (`docs/`, `mediciones/`, `CHANGELOG.md`, un borrador de informe en `INTI-VAMO-ARRIBA/informe/` que describe la versión vieja del 06/11). Notebook de simulación: `simulaciones/SIMULACIONES_CLEAN.ipynb` (rama INTI-VAMO-ARRIBA).
- Mediciones del INTI: `mediciones inti/2026-11-27/` (`encoder_sweep_*.csv`, `test_pasos_*.csv`, `hp8153a_*.csv`, `interfaz_*.csv`). El medidor real es un HP 8152A con cabezal HP 81520A, aunque los archivos digan 8153A.

## Firmware final (17/11), valores que usa el informe

RP2040 a 250 MHz; TB6612 con PWM a 20 kHz, en modo tensión, amplitud 0,8; MT6835 por SPI a 8 MHz, 21 bits, 30 períodos por vuelta (60 imanes Ø3×5 N35); husillo de 5 mm; motor de 50 pares de polos; recorrido 0–255 mm. Núcleo 1: servo libre a ~16 kHz. Núcleo 0: perfil trapezoidal a 2 kHz (2 mm/s y 5 mm/s² por defecto, máximo 5 mm/s), comandos G-code y telemetría (28 bytes, cabecera 0xAA 0x56, 1 kHz desde la interfaz). Lazo: posición solo P (KP 120, KI 0) más realimentación anticipada de la velocidad del perfil; velocidad PI (KP 0,09, KI 30, que pasa a 60 por debajo de 0,5 mm/s), estimada con diferencias de cuentas por la pendiente de la tabla y filtrada con τ = 4 ms; adelanto limitado a ±81°; compensación de cogging por debajo de 2 mm/s; corte si el error supera 1 mm durante 0,5 s. Calibración M56: homing contra el tope a 1,6 mm/s, barrido de 400°, se descartan 15° en cada punta, tabla de 1024 nodos ajustada con el algoritmo de Thomas; se rechaza si el residuo supera 0,5°, si hay más de 5 % de campo débil o si los períodos por vuelta no dan 30 ± 0,2.

## Estructura de archivos

- `informe/main.tex`: preámbulo, título y bibliografía (`thebibliography`). Define `\pendiente{…}` (texto en rojo para lo que falta confirmar).
- `informe/secciones/`: `introduccion.tex`, `desarrollo.tex`, `resultados.tex`. Faltan `conclusiones.tex` y el Resumen.
- `informe/figuras/`: PDF y PNG generados. `informe/figuras/scripts/`:
  - `estilo.py`: estilo común (fondo blanco, serif STIX porque cmr10 no tiene acentos, coma decimal, castellano, ancho de texto 16 cm, ida en azul y vuelta en naranja).
  - `fig_simulacion.py`: mapa de CV y ángulo del campo (magpylib, ~1,5 min).
  - `fig_esquema.py`: esquema del montaje. El MT6835 va sobre la llanta de la rueda, tangente a su borde.
  - `fig_lazo.py`: diagrama de bloques del lazo según el firmware final.
  - `fig_circuito.py`: conexionado (Pico, TB6612, MT6835, fuente de 12 V limitada a 2 A, motor). Pines de `hw_config.h`: AIN1/AIN2/PWMA/BIN1/BIN2/PWMB/STBY → GP2–GP8, SPI0 CSN/SCK/MOSI/MISO → GP17–GP20; lógica a 3,3 V desde la Pico (confirmado por los autores el 04/12). La placa es una Raspberry Pi Pico W (las fotos muestran una Pico WH), aunque el firmware compile con `board = rpipico`.
  - `fig_resultados.py`: todas las figuras y números de Resultados. Imprime en consola cada valor que cita el texto.
- `analisis/analisis_mediciones.ipynb` (04/12): cuaderno con todo el análisis de datos, ejecutado y con salidas. Importa los algoritmos de `fig_resultados.py` (no los duplica) y redibuja las figuras del informe en línea sin sobrescribir los PDF. Aplica un análisis completo de nueve paneles (`analizar()`) a las 26 secuencias, analiza los 5 barridos y el registro en reposo, y termina con una tabla que compara cada número del informe con el recalculado. Necesita numpy, scipy, matplotlib y pandas (no magpylib). Diferencias que encontró con el texto: la vuelta del barrido de 14:46:21 da 29,990 períodos por vuelta (el informe usa solo las idas), y el "10 a 47 nm RMS con 0,2–0,3 s" de 3.6 vale a 1–2 mm (20 a 47) e incluye a E, pero la secuencia de 12:15:24 a 127,5 mm da 1,6 nm.
- Entorno para regenerar figuras: `python -m venv .venv` y `.venv\Scripts\pip install magpylib numpy scipy matplotlib`, después correr el script desde `informe/figuras/scripts`. Usar `PYTHONIOENCODING=utf8` en la consola.
- No hay LaTeX local: los autores compilan en Overleaf. `informe_overleaf.zip` se regenera con `Compress-Archive -Path 'informe\*' -DestinationPath 'informe_overleaf.zip' -Force`. Después de cada cambio, decirles qué archivos subir y a qué carpeta. Overleaf no borra archivos viejos al subir.

## Estado al 01/12/2026

- Introducción: escrita, con simulaciones ampliadas (pedido de los autores), teoría del Michelson y errores e_t, e_m y e.
- Desarrollo experimental: escrito (eje y sensor, firmware con diagrama del lazo, mediciones con el encoder, medición en el INTI con la lentitud del HP como limitación principal).
- Resultados: reescritos el 01/12 (el texto anterior quedó en `propuesta/resultados_original.tex`; la crítica, en `propuesta/critica_resultados.md`). Versión actual (centrada en la secuencia D; las versiones previas de texto, script y figuras están en `propuesta/originales/`): 3.1 barridos del encoder, 3.2 tabla de secuencias y error de seguimiento de D (Fig. res_encoder_pasos), 3.3 reconstrucción, ruido y deriva, 3.4 escala, deriva e histéresis de D con el modelo x_i = s·x_e + d·t + h·σ + c (Fig. res_interferometro), 3.5 avance paso a paso de D (Fig. res_pasos_carro), 3.6 comparación con las demás: Tabla `tab:comparacion` con el mismo análisis para A–F (e_t RMS, e_t medio por sentido, s, h, d, avance por paso p10–p90; lo imprime `tabla_secuencias()`), y párrafos que explican las diferencias (espera → e_t en B, C y E; mesetas y saltos en A; juego de ~120 nm en B y C; escala que depende de la posición en E y F). Apéndice (`secciones/apendice.tex`, después de Conclusiones): una figura por secuencia distinta de D, `ap_secuencia_A`, `ap_secuencia_B` y `ap_secuencia_F`.
- D: e_t 0,35 nm RMS (máx 1,1); s = 0,68, d = 1,28 nm/s, h = −2 ± 7 nm, residuo 17 nm; pendientes ida 0,94 / vuelta 0,42; 50 pasos en el flanco, carro 0,11–1,8 veces el paso (p10–p90) contra 0,96–1,03 el motor, con la deriva (5 nm por paso) descontada.
- Las secuencias se nombran siempre por letra: A = pasos de 1 nm (`151218`), B = ida y vuelta a 1 mm con 2 s (`145336`), C = repetición de B en el mismo lugar seis minutos después (`145942`), D = ida y vuelta a 2 mm con 4 s (`150447`), E = 1000 pasos de 10 nm desde el origen (`114236`), F = 50 µm ida y vuelta a 127,5 mm, una hora (`121631`, vuelta cortada en 36,5 µm; sin figura, solo texto en 3.5). No volver a usar I, II, III ni "origen".
- Conclusiones: escritas el 01/12 (`secciones/conclusiones.tex`): frase clave al inicio (servo de resolución nanométrica en el motor; el carro acompaña en promedio, limitado por la transmisión), resultados del encoder, del lazo y del interferómetro, limitaciones de la medición, qué faltó medir, cómo medirlo y mejoras del eje.
- Recortes (01/12): la versión de 17 páginas reales quedó en `propuesta/antes_de_recortes/`. Se sacó la figura `sim_angulo_campo`, se condensaron simulación, Michelson, firmware y telemetría, la reconstrucción de fase pasó de 3.3 a 2.4 (3.3 ya no existe; ruido y deriva abren 3.4), se quitó "En síntesis" y las figuras de Resultados y del Apéndice bajaron a 2,4 pulgadas de alto. Estimación: ~14 páginas (calibrada con las 17 reales). Las Conclusiones retoman resultados y no deben mencionar nada nuevo (pedido de los autores).
- Faltan: Resumen y llegar a 12 páginas.
- Pendientes de los autores: esquema del interferómetro; si el carro tocaba el tope al empezar la secuencia desde el origen (`\pendiente` en 3.4); captura actualizada del ensamble CAD (la del cuaderno tiene el encoder en la orientación vieja).
- Posibles recortes ya conversados: figura del ángulo del campo en la Introducción, párrafo de errores del Michelson, telemetría en Desarrollo, y la descripción del barrido en 2.3, que repite parte de 3.1.

## Secuencias y resultados clave (del script, para Conclusiones y Resumen)

- Secuencias del INTI usadas: pasos de 1 nm a 3 mm (`151218`); 1000 pasos de 10 nm desde el origen (`114236`); idas y vueltas de 1 µm con pasos de 20 nm: I = `145336` (1 mm, 2 s), II = `145942` (1 mm, 2 s), III = `150447` (2 mm, 4 s). La de 127,5 mm (`121631`, secuencia F) sí se reconstruye con el mismo método.
- Encoder: 29,998 a 30,006 períodos por vuelta; no linealidad de 11 a 14° de encoder RMS (0,37–0,46° de motor, 5–6 µm), ondulación dominante de 60 por vuelta; repetible entre vueltas (correlación 0,995–0,997); ida y vuelta corridas por el atraso del rotor (~35° eléctricos por sentido).
- Pasos según el encoder: 1 nm con e_t de 0,33 nm RMS; en la secuencia I, e_t de −3,5 / +3,3 nm (el motor se pasa del objetivo); con 4 s de espera, 0,35 nm RMS; con esperas de 0,2–0,3 s, 10–47 nm RMS.
- Interferómetro: ruido del medidor 0,09 µW, equivalente a 0,4 nm en el flanco; deriva en reposo ~1,5 nm/s según el script (el texto viejo decía 1,4 y "17 nm en 10 s", que el script no imprime), con el encoder quieto en 1 nm.
- Modelo: B s = 1,00 ± 0,01, d = 1,2 nm/s, h = 127 ± 17 nm; C s = 1,18, d = 0,63, h = 112; D s = 0,68, d = 1,28, h ≈ 0 (la deriva acumula ~500 nm en D). E: pendiente 0,57 hasta 8 µm y 1,27 después. B y C están desplazadas 0,6 µm (solo comparten 0,36 µm), no son "el mismo lugar".
- F (`secuencia_larga()` en el script): e_t 1,86 nm RMS durante la hora; escala local en tramos de 1 µm de 0,4 a 2, con correlación ida/vuelta 0,71 (la vuelta pasa hasta 54 min después) → la escala depende de la posición y se repite; el modelo de escala única no la describe (residuo 900 nm). Con tramos de 2,5 µm la correlación depende de dónde empiezan (0,65–0,9), por eso se usa 1 µm.
- En A, saltos de más de 20 nm entre lecturas separadas por 0,45 s (la deriva aporta <1 nm); su deriva acumulada (~80 nm en 53 s) impide usar su pendiente media como escala.
- Paso a paso: en los pasos de 1 nm el carro avanza por mesetas y saltos (~20 nm de apartamiento, contra <1 nm de ruido); en 641 pasos de 10–20 nm, el carro va de 0,17 a 1,6 veces el paso (percentiles 10 y 90) contra 0,76 a 1,15 en el encoder; los saltos del carro no se correlacionan con el error ni con el desvío del encoder.
- Conclusión central: el lazo sobre el encoder del motor resuelve y mantiene posiciones a escala nanométrica, pero el carro solo lo acompaña en promedio: avance intermitente, juego de ~120 nm al invertir y escala que varía con la posición (repetible, a escala de micrómetros). Todo eso es e_m, invisible para el encoder, y supera en uno a dos órdenes de magnitud al error de seguimiento. La deriva (origen probablemente térmico; el motor disipa 2–3 W aun quieto) y la lentitud del HP limitaron la medición.
