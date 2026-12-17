# Revisión

- `hyperframes check`: ok. Única advertencia: la película no tiene sonido (no hay fuente de música disponible).
- Revisados en snapshot: 1.5, 8, 10.5, 13.8, 17.6, 19.5, 20.7, 23, 27, 30, 35, 37.3, 42 y 43.75 s. Revisado un fotograma del MP4 final a 13.8 s.
- Corregido tras la primera revisión:
  - El título "Saber cuándo pasa. Sin adivinar." se encimaba con el techo: ahora va en una línea a 78 px.
  - La etiqueta "Con la plataforma" quedaba tapada por el reloj: se movió a x = 1150.
  - Textos pequeños de la notificación subidos a 28 px.
  - "RECOLECCIÓN" en el camión se cortaba con la cabina: reducido a 34 px.
- Pendiente: música y efectos (motor del camión, aviso de notificación, globos de chat).

## Sonido (ElevenLabs)

- Música (API de música) y 8 efectos (API de efectos) en `assets/audio/`; originales MP3 en `assets/audio/src/`.
- Colocados en `index.html` con su golpe un fotograma después de la imagen. Onsets medidos en el render: 1.02, 2.23, 3.42, 5.42, 8.82, 10.03, 11.63, 17.8 s, coinciden con bolsas, globos, aviso y colapso.
- El render directo da -21.3 LUFS. El MP4 entregado se pasó por ffmpeg (loudnorm a -16 y limitador): -16.4 LUFS, pico -1.0 dBTP, sin clipping. Al volver a renderizar hay que repetir ese paso.
- Medido, no escuchado.
