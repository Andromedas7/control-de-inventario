# control-de-inventario

Aplicación en Python para registrar productos, controlar stock y generar reportes de inventario de manera eficiente.

## Requisitos

- Python 3.8 o superior
- No requiere instalar dependencias externas

## Ejecución

```bash
python3 main.py
```

## Funcionalidades

El sistema opera por menú en consola:

| Opción | Descripción |
|--------|-------------|
| 1 | Registrar producto (código, nombre, categoría, descripción, unidad, stock mínimo, precio y stock inicial) |
| 2 | Registrar movimiento de entrada o salida |
| 3 | Buscar producto por código |
| 4 | Reporte de inventario general (tabla con valores y estado de stock) |
| 5 | Alertas de stock crítico |
| 6 | Indicadores consolidados (totales, valor del inventario, tasa de rotación) |
| 7 | Historial cronológico de movimientos |
| 8 | Monitoreo de stock (verificación de alertas) |
| 0 | Salir |

## Notas

- Los datos se almacenan **solo en memoria** durante la ejecución. Al cerrar el programa, la información no se guarda.
- Las validaciones impiden códigos duplicados, campos vacíos, cantidades no positivas y salidas que superen el stock disponible.

## Estructura del código

- `productos`: diccionario indexado por código único
- `movimientos`: lista con el historial de operaciones en orden cronológico
