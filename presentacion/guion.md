# Guion de la charla (Labo 6)

Para decir en voz alta, con tono de charla. Los datos son los mismos que en las notas de cada diapositiva; lo que cambia es cómo se dice. `[clic]` marca dónde aparece algo nuevo en la misma diapositiva. Los tiempos son a ritmo de charla (unas 130 palabras por minuto); en total son 2056 palabras, unos 16 minutos sin contar el respaldo; con las pausas y el cambio de orador, contar 2 o 3 más.

## 1. Portada  (~34 s)

Hola, ¿qué tal? Somos Francisco y Tiago. Este cuatrimestre estuvimos trabajando en el Laboratorio de Láseres del INS, en la UNSAM. Les queremos contar cómo hicimos para que un motor paso a paso de lo más común, de esos que se mueven a saltitos de casi dos grados, avance de a diez nanómetros. Y también qué pasó cuando fuimos a fijarnos si el carro, la pieza que el motor mueve, lo acompaña de verdad.

## 2. Para qué  (~48 s)

Primero, ¿para qué sirve esto? En el laboratorio hacen micromaquinado con láser: pulsos de femtosegundos que, enfocados, arrancan material en un puntito muy chico. Para dibujar algo no se mueve el láser, se mueve la muestra abajo del foco. O sea que el dibujo sale tan prolijo como sea el movimiento.

El eje que armamos es este. Un motor hace girar un husillo, que es básicamente un tornillo de precisión, y la tuerca arrastra un carro, que es donde va la muestra. Por cada vuelta del motor, el carro avanza cinco milímetros. Y la idea era que ese carro se mueva de a nanómetros.

## 3. Escala  (~42 s)

Para que se den una idea de lo chico que es eso, miren esta escala, que es logarítmica. Un pelo mide unos setenta micrómetros. Un paso normal de este motor, de un grado ocho, con este husillo de cinco milímetros, mueve el carro veinticinco micrómetros: más o menos un tercio de pelo. Nosotros queríamos pasos de diez nanómetros, o sea, dos mil quinientas veces más chicos. Y esto en rojo, trescientos dieciséis nanómetros, es una franja de luz láser. Acuérdense de este número, porque después va a ser nuestra regla.

## 4. La pregunta de la charla  (~63 s)

Esta diapositiva es el mapa de toda la charla. Hay tres posiciones. La que le pedimos al motor, la que mide el encoder, que está pegado al motor, y dónde está realmente el carro.

`[clic]` Entre lo que pedimos y lo que mide el encoder está el error de seguimiento: lo que el control no llega a corregir. Eso el encoder lo ve.

`[clic]` Entre el motor y el carro está toda la mecánica: el husillo, la tuerca, el juego, la fricción. Y eso el encoder no lo ve, así que el control tampoco lo puede corregir.

`[clic]` Entonces, para saber dónde está el carro necesitamos alguien de afuera que lo mida, y ese juez va a ser un interferómetro. Así que primero les contamos cómo hicimos para que el motor sepa dónde está, y después qué vio el interferómetro.

## 5. El sensor  (~57 s)

Para que el motor sepa dónde está usamos un encoder magnético, que es un chip que mide para dónde apunta el campo magnético. Lo normal es pegarle un imán al eje del motor: el motor da una vuelta, el campo da una vuelta. El truco lo sacamos de un proyecto que se llama Open Micro-Manipulator, que es de donde es esta foto: poner una fila de imanes alternados. Así el campo da una vuelta entera cada dos imanes.

Nosotros pusimos sesenta imanes, entonces el campo gira treinta veces por cada vuelta del motor. El chip distingue unos dos millones de posiciones por vuelta del campo, así que, haciendo la cuenta, la resolución da ocho centésimas de nanómetro. Ojo, eso es en el papel.

## 6. Antes de imprimir, simular  (~59 s)

Antes de imprimir nada, simulamos el campo de la fila de imanes. Estas flechas muestran cómo va girando la dirección del campo a lo largo de la fila. La pregunta era dónde poner el sensor. Si lo ponés lejos, el campo es muy débil. Si lo ponés a la altura del medio de los imanes, el campo apunta para arriba o para abajo y nada más, y la lectura te queda en escalones, como ven en el gráfico. Lo que queremos es que el ángulo crezca parejo, como una rampa, y con campo suficiente para el chip. Estas son de las primeras simulaciones, con imanes más grandes. Con el mismo criterio después elegimos el imán final, de tres milímetros, y pusimos el sensor apenas afuera del borde.

## 7. Lo que salió mal  (~48 s)

Obviamente no salió todo bien de entrada. En la primera versión, que es esta, la placa del sensor estaba paralela a la cara de la rueda. Medía, pero perdía vueltas del campo, y un encoder que pierde vueltas no sirve para nada. Volvimos a la simulación y vimos por qué: en ese plano el campo es débil y se tuerce hasta noventa y ocho grados de donde debería apuntar. La solución fue girar la placa noventa grados y dejarla tangente al borde de la rueda, para que el chip mida justo donde el campo gira parejo. Y con eso dejó de perder vueltas.

## 8. Armado  (~30 s)

La rueda y el soporte del sensor los diseñamos en Onshape y los imprimimos en PLA, con los imanes de neodimio encastrados, alternando la polaridad. La electrónica es bastante simple: una Raspberry Pi Pico W, que sale unos pocos dólares, y un driver para las dos bobinas del motor. Esta foto es la primera prueba en la protoboard, la primera vez que el motor giró.

## 9. El control  (~52 s)

Un motor paso a paso normalmente avanza a saltos. Nosotros lo usamos de otra forma. Piensen que el campo de las bobinas tira del rotor como si fuera un imán que va un poquito adelante: cuanto más adelante lo ponés, más fuerza hace. El control lee el encoder unas dieciséis mil veces por segundo, compara con la posición que queremos y decide cuánto adelantar el campo. Y así el motor deja de saltar y se porta como un servo. Además, cuando lo prendés se calibra solo: busca el tope, aprende la tabla que corrige al encoder y también el tironeo propio del motor. A la derecha está la interfaz que programamos para manejarlo.

## 10. El encoder  (~56 s)

Vamos a los resultados, primero el encoder solo. Hicimos girar el motor varias vueltas y contamos cuántas vueltas daba el campo. Tenían que ser treinta, y fueron treinta, con diferencias de milésimas y sin un solo salto. O sea, la rueda cuenta bien.

Perfecta no es: antes de calibrar, el error de lectura equivale a cinco o seis micrómetros de carro, porque el campo real no gira tan parejo como el simulado. Pero lo bueno es que ese error se repite casi igual de una vuelta a la otra: la correlación da cero coma nueve nueve cinco, casi uno. Y algo que se repite se puede corregir, así que el sistema mide su tabla de corrección cada vez que se prende.

## 11. Lo que ve el encoder  (~52 s)

Ahora el control andando. Esto es una ida y vuelta de un micrómetro en pasos de veinte nanómetros, esperando cuatro segundos en cada punto. A la izquierda tienen la escalera que pedimos y lo que lee el encoder: se pisan, incluso cuando cambia de sentido. A la derecha, el error de seguimiento, en valor cuadrático medio, da cero coma treinta y cinco nanómetros, que es más o menos el tamaño de un átomo. Eso es el mejor caso, eh. Con pasos de diez nanómetros, esperando tres décimas de segundo, durante una hora, anduvo por los dos nanómetros. Pero todo esto lo dice el encoder. La pregunta es si el carro hace lo mismo.

## 12. El juez externo  (~55 s)

Para ver al carro fuimos al INTI, al Laboratorio de Metrología Óptica y Dimensional, donde trabajamos con Liliana Alvarez y Pablo Etchepareborda. Usamos un interferómetro de Michelson con un láser de helio-neón, y uno de los espejos va arriba del carro. Cada vez que el carro avanza trescientos dieciséis nanómetros, que es media longitud de onda, la luz en el detector pasa por una franja completa. Es una regla hecha de luz, que no tiene nada que ver con el motor. El problema fue el medidor: tardaba casi dos décimas de segundo por lectura, así que solo pudimos medir con el carro quieto, punto por punto. Una ida y vuelta de cincuenta micrómetros nos llevó más de una hora.

## 13. Lo que ve el interferómetro: franjas  (~61 s)

Esto es lo que vio el interferómetro en la misma ida y vuelta de un micrómetro que les mostramos con el encoder. A la izquierda, la luz en el detector: cada franja se recorre en un montón de puntos, así que el carro sí se mueve en pasos mucho más chicos que una franja. Bien.

Hubo una complicación, igual: aun con todo quieto, la señal se corría cerca de un nanómetro por segundo. No sabemos si se movía el carro o el camino de la luz, así que la tratamos como una deriva y la sacamos con un ajuste. Una vez que la sacás, ida y vuelta caen sobre una recta, pero no sobre la diagonal. O sea, el carro no avanza exactamente lo mismo que el motor. Ya volvemos a eso.

## 14. Los saltos  (~52 s)

Ahora miremos paso por paso. En gris, el motor según el encoder: escalones parejitos. Ocho de cada diez pasos quedan entre cero coma noventa y seis y uno coma cero tres veces el paso que pedimos. En azul, el carro según el interferómetro: se queda casi quieto varios pasos y de golpe avanza veinte o cuarenta nanómetros. Sus pasos van de un décimo a casi el doble de lo que pedimos. Es como cuando empujás un mueble pesado: la fricción lo frena, no se mueve, no se mueve, hasta que la fuerza alcanza y de repente salta. Y esos saltos el encoder no los registra, así que el control ni se entera.

## 15. El juego  (~60 s)

Otra ida y vuelta, en otro lugar del recorrido y esperando dos segundos. A la izquierda se ve que, con esa espera, el motor queda unos cuatro nanómetros pasado. A la derecha está lo importante. Si no hubiera juego, la ida y la vuelta caerían sobre la misma recta. Acá caen sobre dos rectas paralelas, separadas unos ciento veinte nanómetros. Lo que pasa es que, cuando invertís el sentido, el motor retrocede todo eso antes de que el carro arranque, porque primero tiene que deshacer la deformación del acople y del husillo, y vencer la fricción. Es como el volante de un auto viejo, que gira un poco en falso. En la medición de cuatro segundos esto no apareció, y no sabemos si fue por la espera o por el lugar.

## 16. La escala que cambia  (~71 s)

Esta es la medición más larga: cincuenta micrómetros de ida y casi cuarenta de vuelta, durante una hora. Lo que graficamos es la diferencia entre lo que avanzó el carro y lo que avanzó el motor. Si el carro siguiera al motor, esto sería una línea plana. Y no: sube hasta casi dos micrómetros, baja hasta menos cuatro y vuelve a subir.

Lo interesante es que la vuelta, en naranja, repite la forma de la ida, aunque pasa por cada punto mucho más tarde. Entonces esto depende sobre todo del lugar, no del tiempo. Puede ser que el husillo o la tuerca tengan irregularidades, que el carro cabecee sobre la guía, o que sea la parte del error del encoder que la calibración no llegó a corregir. Y es lo mismo que ya asomaba en la ida y vuelta corta: cuánto avanza el carro por cada nanómetro del motor cambia según dónde estés.

## 17. En resumen  (~55 s)

Entonces, para cerrar. El encoder de imanes con la rueda impresa funciona: cuenta treinta vueltas del campo por vuelta del motor y no pierde ninguna. Con eso, el control lleva al motor a cada posición con un error del orden del nanómetro. Pero el carro lo sigue solo en promedio: avanza a los tirones, tiene un juego de unos ciento veinte nanómetros y en recorridos largos se separa del motor hasta cuatro micrómetros. En pasos cortos eso ya es entre diez y cien veces el error del control. Así que lo que hoy limita al eje ya no es el control: es lo que pasa entre el motor y el carro, que es justo lo que el encoder no ve.

## 18. Lo que sigue  (~55 s)

¿Y cómo seguimos? En Labo 7 vamos a medir con otro tipo de interferómetro, para caracterizar pasos de micrómetros, que son los que importan para maquinar. También queremos medir con el carro en movimiento, con un detector rápido y otro en cuadratura, que además te dice para qué lado va. Y en el eje, como la variación de escala se repite, se puede medir y corregir con una tabla, igual que hoy corregimos al encoder. El juego se puede compensar en el firmware, y los saltos se pueden achicar precargando la tuerca.

Queremos agradecer a nuestros directores, Gastón Corthey y Martín Gambarotta, y a Liliana Alvarez y Pablo Etchepareborda, del INTI. Muchas gracias, y si tienen preguntas, las respondemos.

## Respaldo: Lo que no entró en el informe  (solo si sale en las preguntas)

Esta la tenemos de respaldo, con cosas que quedaron afuera del informe. Arriba, el campo en tres dimensiones: queda lindo, pero no nos dijo nada que no dijeran los cortes en dos dimensiones. Al lado, el soporte del sensor, que se puede ajustar. Abajo, dos grados de imán distintos dan prácticamente la misma recta: la forma del campo la pone la geometría, y el grado del imán solo cambia qué tan fuerte es. Y a la derecha, el primer gráfico rápido que sacamos en el INTI, con las franjas punto por punto.
