# Mariachii Enhanced · diagnóstico experimental 0.1
Proyecto independiente basado en [Mariachii 01.000.004 de Mihawk](https://github.com/mihawk-99/PS5_Mariachii/releases/tag/01.000.004). GPL-3.0-only. El parche modifica la presentación de estadísticas en tres ficheros. Se mantienen los créditos y las condiciones originales. Este kit no contiene un ejecutable de PS5.

## Hallazgo y cambio
La rama de presentación en kernel/ipc_hle.cpp ya calcula el percentil 99 de hasta 300 intervalos entre notificaciones de presentación. La gráfica de ui/perf_overlay.cpp usa 120 muestras, recorta a 100 ms y limita la altura de las barras a 33,33 ms. Por eso un pico corto y uno más largo pueden resultar indistinguibles. El parche transmite el P99 ya calculado desde kernel/ipc_hle_gpu.cpp a PerfFrameSample y lo muestra en el panel completo al llenar la ventana. No cambia la sincronización, la memoria de texturas, los shaders ni la resolución. No mide la latencia del mando ni certifica los FPS visibles del televisor.

Un P99 de 25 ms significa que al menos el 99 % de los intervalos de esa ventana fueron de 25 ms o menos. Menor suele ser mejor a igual objetivo. Puede ocultar tres pausas aisladas en 300 muestras. La ventana se actualiza periódicamente. El máximo y los cierres deben registrarse aparte.

## Pruebas y compilación
En Linux x86-64 con Python 3.12, g++, curl, patch, tar y sha256sum ejecutar:

- `bash run.sh test` comprueba la huella del archivo, el inventario, la aplicación del parche, cinco casos del código C++ extraído y las pruebas Python de las herramientas. GitHub Actions ejecuta solo este modo.
- `bash run.sh base` intenta compilar el original en un directorio nuevo.
- `bash run.sh p99` hace lo mismo con el parche. Los directorios de trabajo se dejan en work/ y se excluyen de Git.

Para compilar se necesita el [entorno de la versión original](https://github.com/mihawk-99/PS5_Mariachii/blob/01.000.004/docs/releasing.md), incluidas las versiones de las herramientas de shaders. Los modos de compilación comprueban presencia, no versiones. No publicar binarios sin las fuentes correspondientes, licencias y avisos. No instalar dos copias con el mismo identificador. No hay validación en consola todavía.

## Comparación general en PS5 base
Usar la misma versión de juego, escena, ajustes, salida y mando. Mantener VSync fijo y desactivar generación de fotogramas para medir la base. Separar primera pasada y repetición sin borrar datos. Probar tres veces por escena durante 60 segundos tras 30 segundos de calentamiento. Registrar el indicador cada cinco segundos y anotar tirones, fallos de imagen y sonido o cierres. Comparar un recorrido rápido, una zona con efectos y una transición de carga. Para memoria, repetir transiciones durante 15 minutos y comparar memoria libre al volver al punto inicial. Ninguna mejora se acepta solo porque suba la media de FPS. En la versión original el P99 puede no estar visible. Marcarlo como no disponible.
