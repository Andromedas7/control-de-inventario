"""
Sistema de gestión de inventario automatizado.
Programación básica - Python puro, datos en memoria.
"""

from datetime import date

# ---------------------------------------------------------------------------
# Almacenamiento estructurado (Etapa 2)
# ---------------------------------------------------------------------------
productos = {}      # dict: clave = codigo unico
movimientos = []    # list: historial cronologico de operaciones

SUBTIPOS_ENTRADA = {
    "1": ("compra", "Compra"),
    "2": ("devolucion_cliente", "Devolución de cliente"),
}

SUBTIPOS_SALIDA = {
    "1": ("venta", "Venta"),
    "2": ("devolucion_proveedor", "Devolución a proveedor"),
}

ESTADOS_STOCK = {
    "sin_stock": "Sin stock",
    "bajo_stock": "Bajo stock",
    "normal": "Normal",
}


# ---------------------------------------------------------------------------
# Etapa 1: Captura y validación
# ---------------------------------------------------------------------------
def campo_obligatorio(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("  Error: este campo es obligatorio.")


def entero_positivo(mensaje):
    while True:
        texto = input(mensaje).strip()
        try:
            numero = int(texto)
            if numero > 0:
                return numero
            print("  Error: ingrese un entero mayor que cero.")
        except ValueError:
            print("  Error: ingrese un número entero válido.")


def entero_no_negativo(mensaje):
    while True:
        texto = input(mensaje).strip()
        try:
            numero = int(texto)
            if numero >= 0:
                return numero
            print("  Error: ingrese un entero mayor o igual a cero.")
        except ValueError:
            print("  Error: ingrese un número entero válido.")


def precio_positivo(mensaje):
    while True:
        texto = input(mensaje).strip().replace(",", ".")
        try:
            precio = float(texto)
            if precio > 0:
                return precio
            print("  Error: el precio debe ser mayor que cero.")
        except ValueError:
            print("  Error: ingrese un precio numérico válido.")


def codigo_disponible(codigo):
    return codigo not in productos


def producto_existe(codigo):
    return codigo in productos


def solicitar_fecha():
    hoy = date.today().isoformat()
    print(f"  Fecha sugerida (hoy): {hoy}")
    personalizada = input("  Ingrese fecha AAAA-MM-DD o Enter para usar la sugerida: ").strip()
    if not personalizada:
        return hoy
    if len(personalizada) == 10 and personalizada[4] == "-" and personalizada[7] == "-":
        return personalizada
    print("  Formato inválido, se usará la fecha de hoy.")
    return hoy


# ---------------------------------------------------------------------------
# Registro de productos y movimientos
# ---------------------------------------------------------------------------
def registrar_producto():
    print("\n--- Registrar producto ---")
    codigo = campo_obligatorio("  Código único: ").upper()
    if not codigo_disponible(codigo):
        print(f"  Error: ya existe un producto con el código '{codigo}'.")
        return

    nombre = campo_obligatorio("  Nombre: ")
    categoria = campo_obligatorio("  Categoría: ")
    descripcion = campo_obligatorio("  Descripción: ")
    unidad = campo_obligatorio("  Unidad de medida: ")
    stock_minimo = entero_positivo("  Stock mínimo requerido: ")
    precio_unitario = precio_positivo("  Precio unitario: ")
    stock_actual = entero_no_negativo("  Stock inicial (0 si no hay): ")

    productos[codigo] = {
        "codigo": codigo,
        "nombre": nombre,
        "categoria": categoria,
        "descripcion": descripcion,
        "unidad": unidad,
        "stock_minimo": stock_minimo,
        "stock_actual": stock_actual,
        "precio_unitario": precio_unitario,
    }
    print(f"\n  Producto '{nombre}' registrado correctamente.")
    ejecutar_monitoreo(silencioso=True)


def elegir_subtipo(opciones, titulo):
    print(f"\n  {titulo}")
    for clave, (_, etiqueta) in opciones.items():
        print(f"    {clave}. {etiqueta}")
    while True:
        opcion = input("  Seleccione opción: ").strip()
        if opcion in opciones:
            return opciones[opcion][0]
        print("  Error: opción no válida.")


def registrar_movimiento():
    print("\n--- Registrar movimiento ---")
    if not productos:
        print("  No hay productos registrados. Registre uno primero.")
        return

    codigo = campo_obligatorio("  Código del producto: ").upper()
    if not producto_existe(codigo):
        print(f"  Error: no existe el producto con código '{codigo}'.")
        return

    print("  Tipo de operación:")
    print("    1. Entrada")
    print("    2. Salida")
    while True:
        tipo_opcion = input("  Seleccione (1 o 2): ").strip()
        if tipo_opcion == "1":
            tipo = "entrada"
            subtipo = elegir_subtipo(SUBTIPOS_ENTRADA, "Motivo de entrada:")
            break
        if tipo_opcion == "2":
            tipo = "salida"
            subtipo = elegir_subtipo(SUBTIPOS_SALIDA, "Motivo de salida:")
            break
        print("  Error: ingrese 1 o 2.")

    cantidad = entero_positivo("  Cantidad: ")
    producto = productos[codigo]

    if tipo == "salida" and cantidad > producto["stock_actual"]:
        print(
            f"  Error: stock insuficiente. Disponible: {producto['stock_actual']} "
            f"{producto['unidad']}."
        )
        return

    fecha = solicitar_fecha()
    responsable = campo_obligatorio("  Responsable: ")
    observaciones = input("  Observaciones (opcional): ").strip()

    if tipo == "entrada":
        producto["stock_actual"] += cantidad
    else:
        producto["stock_actual"] -= cantidad

    movimientos.append({
        "fecha": fecha,
        "tipo": tipo,
        "subtipo": subtipo,
        "codigo_producto": codigo,
        "cantidad": cantidad,
        "responsable": responsable,
        "observaciones": observaciones if observaciones else "-",
    })

    print(f"\n  Movimiento registrado. Stock actual: {producto['stock_actual']} {producto['unidad']}.")
    ejecutar_monitoreo()


def buscar_producto():
    print("\n--- Buscar producto ---")
    if not productos:
        print("  No hay productos registrados.")
        return

    codigo = campo_obligatorio("  Código: ").upper()
    if not producto_existe(codigo):
        print(f"  No se encontró el producto '{codigo}'.")
        return

    p = productos[codigo]
    estado = ESTADOS_STOCK[clasificar_stock(p["stock_actual"], p["stock_minimo"])]
    valor_total = p["stock_actual"] * p["precio_unitario"]

    print(f"\n  Código:           {p['codigo']}")
    print(f"  Nombre:           {p['nombre']}")
    print(f"  Categoría:        {p['categoria']}")
    print(f"  Descripción:      {p['descripcion']}")
    print(f"  Unidad:           {p['unidad']}")
    print(f"  Stock actual:     {p['stock_actual']}")
    print(f"  Stock mínimo:     {p['stock_minimo']}")
    print(f"  Precio unitario:  {p['precio_unitario']:.2f}")
    print(f"  Valor total:      {valor_total:.2f}")
    print(f"  Estado:           {estado}")


# ---------------------------------------------------------------------------
# Etapa 3: Procesamiento y cálculo automático
# ---------------------------------------------------------------------------
def clasificar_stock(stock_actual, stock_minimo):
    if stock_actual == 0:
        return "sin_stock"
    if stock_actual <= stock_minimo:
        return "bajo_stock"
    return "normal"


def calcular_valor_total_inventario():
    total = 0.0
    for producto in productos.values():
        total += producto["stock_actual"] * producto["precio_unitario"]
    return total


def detectar_inconsistencias():
    advertencias = []
    codigos_con_movimiento = set()
    for mov in movimientos:
        codigos_con_movimiento.add(mov["codigo_producto"])

    for codigo, producto in productos.items():
        if producto["stock_actual"] < 0:
            advertencias.append(
                f"Stock negativo en '{codigo}' ({producto['nombre']}): "
                f"{producto['stock_actual']}"
            )
        if producto["stock_actual"] > 0 and codigo not in codigos_con_movimiento:
            advertencias.append(
                f"'{codigo}' tiene stock sin movimientos registrados "
                f"(posible stock inicial)."
            )
    return advertencias


def calcular_unidades_salida():
    total = 0
    for mov in movimientos:
        if mov["tipo"] == "salida":
            total += mov["cantidad"]
    return total


def calcular_stock_total_actual():
    total = 0
    for producto in productos.values():
        total += producto["stock_actual"]
    return total


def calcular_tasa_rotacion():
    unidades_salida = calcular_unidades_salida()
    stock_total = calcular_stock_total_actual()
    if stock_total > 0:
        return unidades_salida / stock_total
    return 0.0


def contar_productos_criticos():
    conteo = 0
    for producto in productos.values():
        estado = clasificar_stock(producto["stock_actual"], producto["stock_minimo"])
        if estado in ("sin_stock", "bajo_stock"):
            conteo += 1
    return conteo


# ---------------------------------------------------------------------------
# Etapa 4: Monitoreo continuo
# ---------------------------------------------------------------------------
def obtener_alertas_criticas():
    alertas = []
    for producto in productos.values():
        stock_actual = producto["stock_actual"]
        stock_minimo = producto["stock_minimo"]
        if stock_actual <= stock_minimo:
            diferencia = stock_minimo - stock_actual
            cantidad_a_reponer = max(diferencia, 0)
            if stock_actual == 0 and cantidad_a_reponer == 0:
                cantidad_a_reponer = stock_minimo
            alertas.append({
                "codigo": producto["codigo"],
                "nombre": producto["nombre"],
                "stock_actual": stock_actual,
                "stock_minimo": stock_minimo,
                "diferencia": diferencia,
                "cantidad_a_reponer": cantidad_a_reponer,
                "unidad": producto["unidad"],
                "estado": clasificar_stock(stock_actual, stock_minimo),
            })
    return alertas


def ejecutar_monitoreo(silencioso=False):
    alertas = obtener_alertas_criticas()
    if not alertas:
        if not silencioso:
            print("\n  Monitoreo: todos los productos tienen stock por encima del mínimo.")
        return

    if silencioso:
        return

    print("\n  *** ALERTA: productos con stock crítico ***")
    for alerta in alertas:
        estado = ESTADOS_STOCK[alerta["estado"]]
        print(
            f"  - {alerta['codigo']} | {alerta['nombre']} | "
            f"Stock: {alerta['stock_actual']} {alerta['unidad']} | "
            f"Mínimo: {alerta['stock_minimo']} | "
            f"Reponer: {alerta['cantidad_a_reponer']} | {estado}"
        )


# ---------------------------------------------------------------------------
# Salidas del sistema
# ---------------------------------------------------------------------------
def generar_reporte_inventario():
    print("\n--- Reporte de inventario general ---")
    if not productos:
        print("  No hay productos registrados.")
        return

    encabezados = [
        ("Código", 8),
        ("Nombre", 18),
        ("Categoría", 14),
        ("Stock", 8),
        ("Unidad", 8),
        ("P. unit.", 10),
        ("V. total", 12),
        ("Estado", 12),
    ]

    linea = "  " + "".join(titulo.ljust(ancho) for titulo, ancho in encabezados)
    print(linea)
    print("  " + "-" * (sum(ancho for _, ancho in encabezados)))

    valor_inventario = 0.0
    for producto in productos.values():
        valor_total = producto["stock_actual"] * producto["precio_unitario"]
        valor_inventario += valor_total
        estado = ESTADOS_STOCK[
            clasificar_stock(producto["stock_actual"], producto["stock_minimo"])
        ]
        fila = [
            producto["codigo"][:8].ljust(8),
            producto["nombre"][:18].ljust(18),
            producto["categoria"][:14].ljust(14),
            str(producto["stock_actual"]).rjust(8),
            producto["unidad"][:8].ljust(8),
            f"{producto['precio_unitario']:.2f}".rjust(10),
            f"{valor_total:.2f}".rjust(12),
            estado[:12].ljust(12),
        ]
        print("  " + "".join(fila))

    print(f"\n  Valor total del inventario: {valor_inventario:.2f}")


def mostrar_alertas_criticas():
    print("\n--- Alertas de stock crítico ---")
    alertas = obtener_alertas_criticas()
    if not alertas:
        print("  No hay productos en estado crítico.")
        return

    for alerta in alertas:
        estado = ESTADOS_STOCK[alerta["estado"]]
        print(f"\n  Código:            {alerta['codigo']}")
        print(f"  Nombre:            {alerta['nombre']}")
        print(f"  Stock actual:      {alerta['stock_actual']} {alerta['unidad']}")
        print(f"  Stock mínimo:      {alerta['stock_minimo']}")
        print(f"  Diferencia:        {alerta['diferencia']}")
        print(f"  Cantidad a reponer:{alerta['cantidad_a_reponer']}")
        print(f"  Estado:            {estado}")


def mostrar_indicadores():
    print("\n--- Indicadores consolidados ---")
    if not productos:
        print("  No hay datos para mostrar indicadores.")
        return

    total_productos = len(productos)
    valor_total = calcular_valor_total_inventario()
    criticos = contar_productos_criticos()
    tasa = calcular_tasa_rotacion()

    print(f"\n  Total de productos registrados: {total_productos}")
    print(f"  Valor total del inventario:     {valor_total:.2f}")
    print(f"  Productos en estado crítico:    {criticos}")
    print(f"  Tasa de rotación:               {tasa:.2f} ({tasa * 100:.2f}%)")
    print("    (unidades de salida / stock total actual)")

    inconsistencias = detectar_inconsistencias()
    if inconsistencias:
        print("\n  Advertencias detectadas:")
        for msg in inconsistencias:
            print(f"    - {msg}")


def mostrar_historial():
    print("\n--- Historial de movimientos ---")
    if not movimientos:
        print("  No hay movimientos registrados.")
        return

    filtrar = input("  Filtrar por código de producto? (s/n): ").strip().lower()
    codigo_filtro = ""
    if filtrar == "s":
        codigo_filtro = input("  Código: ").strip().upper()

    print()
    for i, mov in enumerate(movimientos, start=1):
        if codigo_filtro and mov["codigo_producto"] != codigo_filtro:
            continue
        nombre = productos.get(mov["codigo_producto"], {}).get("nombre", "Desconocido")
        print(f"  [{i}] Fecha:         {mov['fecha']}")
        print(f"      Tipo:          {mov['tipo']} ({mov['subtipo']})")
        print(f"      Producto:      {mov['codigo_producto']} - {nombre}")
        print(f"      Cantidad:      {mov['cantidad']}")
        print(f"      Responsable:   {mov['responsable']}")
        print(f"      Observaciones: {mov['observaciones']}")
        print()


# ---------------------------------------------------------------------------
# Menú principal
# ---------------------------------------------------------------------------
def mostrar_menu():
    print("\n" + "=" * 40)
    print("   SISTEMA DE GESTIÓN DE INVENTARIO")
    print("=" * 40)
    print("  1. Registrar producto")
    print("  2. Registrar movimiento (entrada/salida)")
    print("  3. Buscar producto por código")
    print("  4. Reporte de inventario general")
    print("  5. Alertas de stock crítico")
    print("  6. Indicadores consolidados")
    print("  7. Historial de movimientos")
    print("  8. Monitoreo de stock (verificar alertas)")
    print("  0. Salir")


def main():
    """
    Punto de entrada principal de la aplicación.
    Inicializa el bucle interactivo del menú para gestionar productos,
    movimientos de inventario, alertas de stock e indicadores de rendimiento.
    """
    print("Bienvenido al sistema de gestión de inventario.")
    print("Los datos se guardan solo en memoria durante esta sesión.")

    while True:
        mostrar_menu()
        try:
            opcion = int(input("\n  Seleccione una opción: ").strip())
        except ValueError:
            print("  Error: ingrese un número válido.")
            continue

        if opcion == 0:
            print("\n  Gracias por usar el sistema. ¡Hasta pronto!")
            break
        elif opcion == 1:
            registrar_producto()
        elif opcion == 2:
            registrar_movimiento()
        elif opcion == 3:
            buscar_producto()
        elif opcion == 4:
            generar_reporte_inventario()
        elif opcion == 5:
            mostrar_alertas_criticas()
        elif opcion == 6:
            mostrar_indicadores()
        elif opcion == 7:
            mostrar_historial()
        elif opcion == 8:
            ejecutar_monitoreo()
        else:
            print("  Opción no válida. Intente de nuevo.")


if __name__ == "__main__":
    main()
