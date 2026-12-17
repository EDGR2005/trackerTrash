# SPEC: Antes y después (storyline C)

GOAL:    El cliente entiende en una mirada que con la página los vecinos ya no adivinan cuándo pasa el camión, y la calle queda limpia.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps.
TIME:    44 s x 30 = 1320 frames. Sin música (no hay fuente de música disponible); se entrega silencioso.

LOOK:
- Lado "antes": cielo #C9CCCA, fachada #A7ABA9, banqueta #8E9290, todo desaturado. Tinta #3A3F3C.
- Lado "después": cielo #DDEFE4, fachada #F3E3C7, puerta #1B5E3F, banqueta #CFC6B4. Tinta #1D2B24.
- Acento #2E8B57 solo en: el camión, la palabra clave de cada título y la notificación.
- Mundo de producto: fondo #EEF6F1 plano. Cierre: fondo #1B5E3F, tinta blanca.
- Tipo: Inter 900 para títulos (64–96 px, tracking -2%), Inter 700 para etiquetas (34–40 px).
- Medio: ilustración plana vectorial (SVG), sin degradados, sombras planas de 0 px de blur con offset 8 px a 18% de opacidad.

OBJECTS: casa con puerta y ventana, banqueta, calle; bolsa de basura negra con nudo; vecino (cabeza + cuerpo); camión recolector verde con cabina y caja; reloj digital compartido arriba; teléfono con bisel negro y la captura real del mockup; globos de chat.

MOTION:
- Entrada: expo.out 0.5–0.7 s. Movimiento del camión: power2.inOut. Salida: power3.in, 40% más corta.
- Globos y bolsas: back.out(1.4) en escala, opacidad sin rebote.
- Cambio de pantalla en el teléfono: blur swap 8 px en 0.18 s.
- Títulos: por palabra, blur 6 px → 0 y opacidad 0 → 1 en 0.13 s, 0.07 s entre palabras. Quietos al aterrizar.

SHOTS:
1. 0–17 s, pantalla dividida. Reloj 6:00 → 9:20. Izquierda: bolsas desde las 6:10, chat "¿ya pasó?", el camión pasa a las 9:12, queda basura y un vecino llega tarde. Derecha: teléfono con "Hoy 9:00–9:30", aviso a las 8:55, el vecino saca la bolsa, el camión la recoge, banqueta limpia.
2. 17–21 s, colapso: la izquierda se desatura y sale por la izquierda (power3.in 0.8 s); la derecha se ensancha a toda la pantalla. Título "Saber cuándo pasa. Sin adivinar".
3. 21–37 s, mundo de producto: teléfono grande con 4 pantallas (chofer, vecino, aviso, separar), un título por pantalla.
4. 37–44 s, cierre: "Ya no hay que adivinar" y la marca "Camión Recolector" escrita letra a letra, quieta 3 s.

BANNED: fondo oscuro vacío, brillos, partículas, degradados morados o azules, tarjetas de vidrio, todo centrado, todo entrando con fade y subida, títulos que se mueven al leerse, tres tarjetas en fila, logo en una esquina.

QA: 1.5 s (bolsa a la izquierda, teléfono a la derecha), 8 s (chat lleno), 10.5 s (aviso), 14 s (camión en ambas mitades), 18 s (colapso), 20 s (título), 23, 27, 31, 35 s (cada pantalla), 42 s (cierre).
