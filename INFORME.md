# Informe

# Trabajo Final Programación II: La Nona Mercedes - Compras

Repositorio:

https://github.com/lauracima-source/nona-mercedes-compras

Alumna:
Cima Maria Laura.


### Introducción

El trabajo consistió en armar una aplicación de consola en Python a partir de nuestro proyecto de Modelado de Sistemas: al menos cuatro clases del diagrama de clases, cuatro casos de uso, tests, un algoritmo de ordenamiento y un menú.

El sistema es para La Nona Mercedes, una panadería y kiosco de barrio. Del diagrama completo elegimos el flujo de **compras a proveedores**: se le hace un pedido a un proveedor, se registra la mercadería que llega y se paga. Hoy el negocio lleva todo esto en un cuaderno, y es justamente donde se pierde el control de qué se pidió, qué llegó y qué se debe.

### Preparación del entorno

Armamos el proyecto con uv. uv crea el entorno virtual, instala las librerías y las registra en el proyecto, todo con un solo programa. Inicializamos el proyecto como uno "plano", que no se instala como paquete:

```bash
uv init --no-package
uv add pytest
```

`uv init` crea el `pyproject.toml` y el `.python-version`. El programa en sí no necesita ninguna librería externa: la única dependencia es pytest, para los tests. `uv add` la registra en el `pyproject.toml` y guarda la versión exacta en el `uv.lock`. En el `.gitignore` pusimos `.venv`, `__pycache__` y `.pytest_cache`, que no se tienen que subir.

Con uv no hace falta activar el entorno: todo se ejecuta anteponiendo `uv run`. Quien clona el repositorio ejecuta `uv sync` y obtiene exactamente el mismo entorno.


### Estructura del proyecto

El código está en un paquete llamado `nona_compras`. Las cuatro clases están juntas en `models.py`: como se usan entre sí, quedan todas a la vista. Además, `ordenamiento.py` tiene el algoritmo de ordenamiento, `sistema.py` los cuatro casos de uso y `datos_ejemplo.py` algunos artículos y proveedores inventados, para poder probar el programa sin cargar nada. Fuera del paquete están `main.py`, que es el menú, y la carpeta `tests`.

Cada archivo se ocupa de una cosa. Las clases y los casos de uso no imprimen nada ni piden datos por teclado: el único que usa `input()` y `print()` es `main.py`. Así la lógica se puede probar con tests sin tener que escribir en el teclado. El `pytest.ini`, con `pythonpath = .`, hace que pytest encuentre el paquete al correr los tests.

### Desarrollo

####  Clases del diagrama

Del diagrama implementamos cuatro clases, todas en `models.py`: Proveedor, Articulo, DetalleCompra y Compra.

En Proveedor, el CUIT se maneja con `@property`: cuando se asigna, pasa por el setter, que le saca los guiones y valida que tenga 11 números (si no es un texto lanza `TypeError`, y si no tiene 11 números, `ValueError`). Como el constructor también asigna el CUIT a través del setter, la validación está escrita una sola vez. Los proveedores no se borran: se dan de baja con `activo = False`. Como dice nuestro caso de uso, la baja impide hacerle compras nuevas, pero se pueden terminar las que ya estaban hechas. En el diagrama, un proveedor abastece muchas compras, y en Python eso es una lista, `compras`.

En Articulo, el stock es privado y de solo lectura: no se puede cambiar escribiendo `articulo.stock = 100`. La única forma es `actualizar_stock()`, que no deja que quede negativo.

DetalleCompra es la clase asociación entre Compra y Articulo. Entre las dos hay una relación de muchos a muchos con datos propios: la cantidad pedida, la cantidad recibida y el costo acordado. Esos datos no son ni de la compra ni del artículo, sino del renglón. El subtotal se calcula con lo pedido mientras la mercadería no llegó, y con lo recibido después.

Compra pasa por varios estados: "En carga" mientras se arma, "Pendiente de recepción" al confirmarla, "Recibida", "Pago a conciliar" y "Pagada". También puede quedar "Descartada". Cada método controla que la compra esté en el estado correcto, así no se puede, por ejemplo, pagar una compra que todavía no llegó.

El sistema utiliza ordenamiento por selección para ordenar proveedores y compras. El algoritmo busca el menor elemento de la parte pendiente y lo ubica en su posición, hasta completar la lista. Realiza una cantidad de comparaciones de orden O(n²), incluso si los datos ya están ordenados. La función recibe una clave que define el criterio, por ejemplo, lambda c: c.numero. Esto permite ordenar proveedores por nombre y compras por número, total o proveedor, sin modificar el orden de la colección original.

El archivo tests/test_clases.py contiene seis pruebas, con al menos una por cada clase. Por ejemplo, una comprueba que confirmar una compra de 20 kg de harina no modifica el stock y que recibirla sí lo incrementa. Los errores esperados se verifican mediante pytest.raises. Estas seis pruebas forman parte del conjunto de 16 tests que ejecuté y aprobaron en 0,39 segundos.


#### Los cuatro casos de uso

Los casos de uso están en la clase `SistemaCompras` (`sistema.py`), que guarda los proveedores y los artículos en diccionarios para buscarlos por CUIT o por código sin recorrer toda la lista:

| Caso de uso | Qué hace | Opción del menú |
|---|---|---|
| CU11 Gestionar proveedores | alta, baja y listado ordenado | 1 |
| CU08 Gestionar compra a proveedor | armar el pedido y confirmarlo o descartarlo | 2 |
| CU09 Registrar recepción de mercadería | cargar lo que llegó y sumar el stock | 3 |
| CU10 Registrar pago a proveedor | registrar el pago y después la conformidad del proveedor | 4 |

En el diagrama de casos de uso, CU11 **extiende** a CU08: si al iniciar una compra el proveedor no está registrado, se lo da de alta y se sigue con la compra. En el programa, eso pasa en el menú de la opción 2.

En CU09 pueden llegar menos unidades de las pedidas: se registra lo que llegó, el stock suma eso y el total a pagar se calcula sobre lo recibido. No se puede recibir más de lo pedido, y si una cantidad está mal no se cambia nada. Si el costo de un artículo cambió, el programa avisa para revisar su precio de venta. En CU10 se admite un único pago por el total recibido; después, cuando el proveedor da el recibo, se registra la conformidad y la compra queda pagada.

![Recepción de mercadería: compra 1 recibida](capturas/03_recepcion.png)

![Registro del pago a proveedor](capturas/04_pago.png)

Cuando una regla no se cumple se lanza un `ValueError` con un mensaje que explica el problema. Después agregamos `datos_ejemplo.py`, con cinco artículos y tres proveedores inventados (uno dado de baja), y los tests de los casos de uso: al menos uno por caso de uso, con casos que salen bien y casos que tienen que dar error. Para no repetir la preparación en cada test usamos un fixture, `sistema`, que arma un sistema nuevo con los datos de ejemplo para cada test. Con `uv run pytest -v` pasaron los 16.

![Tests en verde](capturas/02_tests.png)

#### Menu de la aplicacion

`main.py` tiene un menú con una opción por caso de uso y una para ver las compras ordenadas. Cuando hay que elegir algo, como el medio de pago, el programa muestra las opciones válidas y vuelve a preguntar hasta que la respuesta sea una de ellas. Los errores que lanzan las clases se atrapan con `try/except`: el menú muestra el mensaje con una ✘ y el programa sigue funcionando.

![Una compra en el menú](capturas/01_compra.png)

### Prueba del listado ordenado

Para comprobar la opción 5 del menú, confirmé dos compras: primero una de $10.000 a Molino San Martín y después otra de $2.000 a Distribuidora El Trigal.

Seleccioné el criterio total y comprobé que el listado mostrara primero la compra de $2.000 y luego la de $10.000. El resultado confirmó el orden ascendente por importe, independientemente del orden de creación.

![Compras ordenadas por total ascendente](capturas/05_compras_ordenadas.png)


### Cómo correr el proyecto

Desde la carpeta del repositorio:

```bash
uv sync
uv run main.py
```

Al arrancar se cargan los datos de ejemplo, así se puede probar todo sin cargar nada. Los datos no se guardan: al cerrar el programa se pierden.

Los tests se corren desde la misma carpeta:

```bash
uv run pytest -v
```

### Posibles ampliaciones

Para que la aplicación fuera sencilla dejamos afuera cosas que están en nuestro modelo:

- Pagar en efectivo solo con la caja abierta, y registrar el egreso en la caja (CU16 y CU17).
- Fechas de pedido, recepción, pago y vencimiento de la mercadería.
- Revisar el precio de venta cuando cambia el costo (CU18, que extiende a CU09).
- Iniciar una compra desde una alerta de stock bajo (CU07).
- Inicio de sesión por roles, y los otros módulos: ventas, producción y mermas.
- Guardar los datos en un archivo o en una base de datos.

### Dificultades

Al consultar git status, recibí el mensaje “fatal: not a git repository”. Inicialicé Git en la carpeta del proyecto y establecí main como rama principal.

Después preparé los archivos y registré la primera versión en el commit b26f31e. Los avisos sobre la conversión de finales de línea de LF a CRLF no impidieron continuar.


### Anexo: diagrama de clases



![Diagrama de clases](capturas/06_diagrama.png)
