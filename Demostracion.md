# Guion de demostración

La exposición dura 10 minutos. Inicia una terminal dentro de la carpeta del proyecto con el entorno virtual activo.

| Tiempo | Qué mostrar |
|---|---|
| 0:00–1:00 | Presentar el problema de diagnosticar saturación desde una sesión SSH en Linux. |
| 1:00–2:30 | Explicar de dónde salen los datos y por qué el porcentaje de CPU requiere dos muestras. |
| 2:30–4:00 | Ejecutar `python main.py` y señalar la carga, el tiempo activo y las barras de CPU y memoria. Dejar pasar dos segundos para apreciar la actualización. |
| 4:00–6:00 | Ordenar con **m**, **c** y **p**. Seleccionar un proceso y mostrar su PID antes y después de un refresco. Buscar `python` con **/**, aplicar el filtro con **Enter** y limpiarlo con **Esc**. |
| 6:00–7:00 | Buscar de nuevo `python` y abrir el detalle con **Enter**. Mostrar el PID, los hilos, la memoria y cómo se parte una línea de comando larga. Pulsar **Esc** para volver y **q** para salir. |
| 7:00–8:30 | En una copia del proyecto, cambiar `mem_max` a 1 y ejecutar el monitor. Mostrar la barra roja y la entrada que aparece en `alertas.log`. |
| 8:30–10:00 | Ejecutar `python -m pytest -q` y `ruff check .`. Cerrar explicando qué proceso revisarías primero y por qué. |

Para preparar un proceso con una línea de comando larga, ejecute lo siguiente antes de abrir el monitor. El proceso termina por sí solo transcurridos 120 segundos.

```bash
python3 -c 'import time; time.sleep(120)' "$(printf 'argumento-%02d ' {1..35})" &
echo $!
```

Busque `python` y abra el detalle del proceso cuyo PID imprimió el último comando. Si quiere mostrar el desplazamiento además del ajuste de línea, reduzca la altura de la terminal y recorra el comando con **↑** y **↓**.
