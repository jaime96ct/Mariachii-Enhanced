# Mariachii Enhanced · experimental 0.3

Proyecto independiente basado en [Mariachii Alpha 1.3, 01.000.004 de Mihawk](https://github.com/mihawk-99/PS5_Mariachii/releases/tag/01.000.004). GPL-3.0-only. Se mantienen los créditos y las condiciones de cada componente. Las pruebas de escritorio no validan ni la estabilidad ni los FPS en PS5.

## Cambios comunes a todos los juegos

- El panel completo muestra P99 y el máximo de la última ventana de presentación con muestras, normalmente 30 presentaciones. Se conserva el último máximo hasta recibir otra ventana. Durante el inicio las ventanas son más cortas.
- La preparación estática de vértices usa espacio local para 16 enlaces y 32 atributos en vez de dos vectores que crecen dinámicamente. Se conservan el orden y los formatos. El coste es hasta 704 bytes de datos en la pila de esa función, según la disposición de Vulkan. La vía dinámica no necesitaba reservas.
- Al elegir texturas para liberar bajo presión, la lista temporal se reserva al encontrar la primera candidata y toma como referencia las entradas activas. No se toca la edad, el orden ni el presupuesto de expulsión. Los 128 KiB evitados en una prueba de tabla vacía con 16.384 huecos son un caso sintético, no memoria permanente recuperada.
- No se han modificado los programas de sombreado ni la sincronización de CPU y GPU. La mejora de preparación de vértices afecta a la creación de pipelines gráficos, no acelera por sí sola el compilador de shaders.

## Reproducción del experimento

Usar una copia limpia del repositorio y las herramientas indicadas en el flujo enhanced.yml. El directorio work/enhanced debe estar libre al empezar. Para reutilizar las fuentes incluidas en un artefacto se puede colocar Mariachii-Source.tar.gz en work/ antes de empezar.

```bash
export JOBS=4
bash build-enhanced.sh prepare
(cd work/enhanced && ./tools/prepare-source.sh && ./tools/build-media.sh --prepare && ./tools/build-media.sh --build)
bash build-enhanced.sh package
```

La comparación de escritorio usa los fragmentos reales de selección y ordenación con entradas sintéticas y una decisión de elegibilidad dispersa simulada e idéntica en ambas versiones. No reproduce la GPU ni comprueba cuándo el sistema libera físicamente las texturas. Para repetirla en una extracción original, ejecutar python3 /ruta/al/proyecto/compare.py --sanitize.

No sustituir la aplicación original sin una copia. Los paquetes comparten PPSA99021. Respaldar la aplicación y las partidas de todos los perfiles. Las pruebas experimentales pueden provocar cierres. No instalar archivos de fuentes como aplicaciones.

## Hallazgo y cambio
La rama de presentación en kernel/ipc_hle.cpp ya calcula el percentil 99 de hasta 300 intervalos entre notificaciones de presentación. La gráfica de ui/perf_overlay.cpp usa 120 muestras, recorta a 100 ms y limita la altura de las barras a 33,33 ms. Por eso un pico corto y uno más largo pueden resultar indistinguibles. El parche transmite el P99 ya calculado desde kernel/ipc_hle_gpu.cpp a PerfFrameSample y lo muestra en el panel completo al llenar la ventana. No cambia la sincronización, la memoria de texturas, los shaders ni la resolución. No mide la latencia del mando ni certifica los FPS visibles del televisor.

Un P99 de 25 ms significa que al menos el 99 % de los intervalos de esa ventana fueron de 25 ms o menos. Menor suele ser mejor a igual objetivo. Puede ocultar tres pausas aisladas en 300 muestras. La ventana se actualiza periódicamente. Anotar también los máximos y cierres.

## Pruebas y compilación
En Linux x86-64 con Python 3.12, g++, curl, patch, tar y sha256sum ejecutar:

- `bash run.sh test` comprueba la huella del archivo, el inventario, la aplicación del parche, cinco casos del código C++ extraído y las pruebas Python de las herramientas. El flujo Diagnóstico P99 ejecuta este modo con NumPy y Pillow.
- `bash run.sh base` intenta compilar el original en un directorio nuevo.
- `bash run.sh p99` hace lo mismo con el parche. Los directorios de trabajo se dejan en work/ y se excluyen de Git.

Para compilar se necesita el [entorno de la versión original](https://github.com/mihawk-99/PS5_Mariachii/blob/01.000.004/docs/releasing.md), incluidas las versiones de las herramientas de shaders. Los modos de compilación comprueban presencia, no versiones. No publicar binarios sin las fuentes correspondientes, licencias y avisos. No instalar dos copias con el mismo identificador. No hay validación en consola todavía.

## Comparación general en PS5 base
Usar la misma versión de juego, escena, ajustes, salida y mando. Mantener VSync fijo y desactivar generación de fotogramas para medir la base. Separar primera pasada y repetición sin borrar datos. Probar tres veces por escena durante 60 segundos tras 30 segundos de calentamiento. Registrar el indicador cada cinco segundos y anotar tirones, fallos de imagen y sonido o cierres. Comparar un recorrido rápido, una zona con efectos y una transición de carga. Para memoria, repetir transiciones durante 15 minutos y comparar memoria libre al volver al punto inicial. Ninguna mejora se acepta solo porque suba la media de FPS. En la versión original el P99 puede no estar visible. Marcarlo como no disponible.

## Versión 0.3 de Jaime96ct · 27 diciembre 2026

Cambios en peak.diff sobre el código de Mihawk. El menú identifica el proyecto derivado y conserva la atribución original. El panel completo indica Enhanced v0.3. AVG usa la suma de intervalos de presentación desde la configuración del panel, incluidas las cargas. >50ms cuenta los intervalos estrictamente mayores que 50 ms. Para comparar un recorrido, anota el contador al inicio y al final y resta los valores. Mantén iguales la duración y ajustes.

La preparación de pipelines cuenta los enlaces UBO, SSBO y de texturas para reservar espacio antes de añadir índices. Se conserva el orden. El recuento adicional tiene coste. Se puede ejecutar python3 test03.py después de bash build-enhanced.sh prepare para comprobar los índices y la telemetría. En 10.000 casos sintéticos con libstdc++ se observaron 176.542 crecimientos de capacidad antes y 29.440 después en esas tres listas. Esto no predice la ganancia en juego. Falta validar en PS5.
