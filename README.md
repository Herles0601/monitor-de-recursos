# Monitor de recursos del servidor
Universidad Tecnológica de Honduras · Programación de Sistemas Abiertos · Equipo 1

Alberto Mariano Lopez Guevara, Marlin Joel Herrera Herrera y Herles Andres Jimenez Matamoros.

## Problema
Los operadores de una empresa de hosting necesitan localizar desde SSH el proceso que satura un servidor. El monitor lee /proc directamente y actualiza la terminal cada dos segundos.

## Preparación en Ubuntu
Extraiga el ZIP y abra una terminal en la carpeta del proyecto. Compruebe que Python sea 3.10 o posterior con `python3 --version`. Si falta el módulo venv, instale el paquete de Ubuntu `python3-venv`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

El monitor usa la biblioteca estándar. Ruff y pytest se utilizan durante el desarrollo.

## Uso
Observe la carga media de 1, 5 y 15 minutos y los porcentajes globales. La CPU de cada proceso se expresa respecto a un núcleo. Un proceso multihilo puede superar el 100 %. La columna MiB muestra memoria residente.

![Panel principal en Ubuntu después de limpiar el filtro](panel.png)

Pulse **m** para ordenar por memoria, **c** por CPU y **p** por PID. Use **/** para buscar por nombre y **Enter** para aplicar el filtro. Pulse **Esc** desde la lista para mostrar todos los procesos de nuevo.

Use las flechas para seleccionar un proceso. Al actualizar las métricas, la selección sigue en ese proceso mientras siga activo y aparezca en la lista. Pulse **Enter** para abrir su detalle. Las líneas de comando largas se ajustan al ancho de la terminal. Si ocupan más espacio del disponible, use **↑** y **↓** para desplazarse por ellas. Pulse **Esc** para volver a la lista o **q** para cerrar el monitor.

![Detalle de un proceso Python con el comando repartido en varias líneas](detalles.png)

Si el nombre contiene q, escribe Q en la búsqueda. El filtro ignora las mayúsculas y la tecla q minúscula cierra el monitor.

## Alertas
Edite cpu_max y mem_max en config.json antes de arrancar. Los valores iniciales son 80 y 90. Cuando se supera un umbral, la barra cambia a rojo en terminales con color y alertas.log registra la hora local. Un episodio continuo genera una sola entrada por recurso.

## Verificación
```bash
python -m pytest -q
ruff check .
git log --oneline
```

Las pruebas cubren contadores de CPU, memoria disponible, tiempo activo, ordenación, búsqueda, alertas, conservación de la selección y ajuste del texto al ancho de la terminal.

## Prueba realizada en UBUNTUSERVER
En Ubuntu 26.04.1 LTS con Python 3.14.4 pasaron las 26 pruebas automatizadas y Ruff terminó sin errores. La prueba se ejecutó dentro de un entorno virtual.

La búsqueda de `python` dejó visibles los procesos que coincidían. Al pulsar **Esc** desde la lista, volvió a aparecer la tabla completa. En el detalle de un proceso Python con 65 argumentos, el comando ocupó varias líneas. Al reducir la terminal a 13 filas y 90 columnas, las flechas permitieron recorrer las líneas que quedaban fuera de la vista.
Pulse n para ordenar los procesos por nombre.

![Resultado de pytest y Ruff en Ubuntu](pruebas.png)
