# Sistema Bancario de Escritorio (Python + Tkinter + SQLite)

Aplicación de escritorio desarrollada en **Python** con **Tkinter** y **SQLite** aplicando **Programación Orientada a Objetos (POO)** en capas. Permite abrir cuentas bancarias, consultar saldos, realizar depósitos y retiros con validaciones estrictas, y mantener un historial persistente de movimientos.

---

## Arquitectura y colaboración entre clases

El proyecto separa responsabilidades en cuatro capas independientes:

1. **Capa de Dominio (`models.py`):**
   - `Cuenta`: encapsula los atributos de la cuenta (`_saldo`, `_numero_cuenta`, `_titular`) y las operaciones `depositar()` y `retirar()`, garantizando que no se permitan montos negativos ni retiros mayores al saldo disponible.
   - `Movimiento`: registra los datos inmutables de cada operación realizada.
   - Excepciones personalizadas (`ErrorBancario`, `TitularInvalidoError`, `MontoInvalidoError`, `CuentaNoEncontradaError`, `SaldoInsuficienteError`).
2. **Capa de Persistencia (`database.py`):**
   - `BancoRepositorio`: gestiona la conexión a SQLite, activa llaves foráneas (`PRAGMA foreign_keys = ON`), usa consultas parametrizadas y guarda la actualización de saldo y el registro del movimiento dentro de una misma transacción (`BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`).
3. **Capa de Reglas de Negocio (`services.py`):**
   - `ServicioBancario`: valida el nombre completo del titular y el formato del importe (positivo y hasta dos decimales), coordina las operaciones sobre el objeto `Cuenta` y solicita el guardado atómico al repositorio.
4. **Capa de Interfaz Gráfica (`gui.py`):**
   - `AplicacionBancaria`: construye la ventana en Tkinter, captura las acciones del usuario, invoca a `ServicioBancario` y muestra resultados o mensajes de error claros sin contener lógica SQL ni reglas de negocio.

---

## Estructura del proyecto

```text
sistema-bancario/
├── main.py          # Punto de entrada e inyección de dependencias
├── models.py        # Clases Cuenta, Movimiento y excepciones
├── database.py      # Acceso a datos SQLite y transacciones
├── services.py      # Validaciones y reglas de negocio
├── gui.py           # Interfaz gráfica en Tkinter
├── test_banco.py    # Pruebas automatizadas de los casos mínimos
├── evidencias/      # Capturas de pantalla de las pruebas realizadas
├── banco.db         # Base de datos SQLite (se crea automáticamente al ejecutar)
└── README.md        # Documentación, manual de usuario y pruebas
```

---

## Inicialización de la base de datos

No es necesario ejecutar scripts externos. Al iniciar la aplicación (`main.py`), `BancoRepositorio.inicializar_bd()` crea automáticamente el archivo `banco.db` con dos tablas relacionadas:

- **`cuentas`**: `id` (PK), `numero_cuenta` (UNIQUE), `titular`, `saldo`, `fecha_creacion`.
- **`movimientos`**: `id` (PK), `cuenta_id` (FK → `cuentas.id`), `tipo` (`Depósito` o `Retiro`), `importe`, `saldo_resultante`, `fecha_hora`.

---

## Guía de instalación y ejecución desde cero

### Requisitos previos
- **Python 3.10 o superior** (compatible con Python 3.8+ gracias a `from __future__ import annotations`).
- No requiere instalación de paquetes externos (`tkinter`, `sqlite3`, `decimal` y `unittest` forman parte de la biblioteca estándar de Python).

### Ejecución en PC (Windows / Linux / macOS)
1. Clona o descarga el repositorio:
   ```bash
   git clone https://github.com/mrtqw777-dotcom/sistema-bancario.git
   cd sistema-bancario
   ```
2. Ejecuta la aplicación de escritorio:
   ```bash
   python main.py
   ```
3. Ejecuta las pruebas automatizadas:
   ```bash
   python test_banco.py
   ```

### Ejecución en Android (Pydroid 3)
1. Crea la carpeta `sistema_bancario` en el almacenamiento interno y coloca los 6 archivos `.py` dentro de ella.
2. Abre `main.py` en Pydroid 3, gira la pantalla a modo horizontal y presiona **Ejecutar (▶)**.
3. Para correr las pruebas, abre `test_banco.py` y presiona **Ejecutar (▶)**.

---

## Manual de usuario

1. **Abrir una cuenta:**
   - En la sección **Abrir cuenta**, escribe el nombre completo del titular (nombre y apellido, solo letras).
   - Presiona **Crear cuenta**. El sistema asignará un número único secuencial (por ejemplo, `0001`) con saldo inicial de `$0.00` y la seleccionará automáticamente.
2. **Consultar una cuenta:**
   - En **Consultar cuenta**, selecciona un número de cuenta de la lista desplegable o escríbelo manualmente y presiona **Buscar**.
   - Se mostrarán el titular, el saldo disponible y el historial de movimientos.
3. **Realizar un depósito:**
   - Con una cuenta seleccionada, escribe un importe positivo con hasta dos decimales en **Importe (MXN)** (ejemplo: `1000` o `250.50`).
   - Presiona **Depositar**. El saldo y la tabla de historial se actualizarán de inmediato.
4. **Realizar un retiro:**
   - Escribe el importe en **Importe (MXN)** y presiona **Retirar**.
   - Si el monto excede el saldo disponible o es inválido, se mostrará un mensaje de error y tanto el saldo como el historial permanecerán intactos.
5. **Consultar historial y estado:**
   - La tabla **Historial de movimientos** muestra fecha y hora, tipo de operación, importe y saldo resultante.
   - La barra inferior indica el resultado de la última operación realizada.

---

## Evidencia y casos de prueba mínimos

### Pruebas automatizadas (`test_banco.py`)
Resultado de ejecución en Pydroid 3:
- `test_flujo_minimo_y_persistencia` ... **ok**
- `test_validaciones_titular_y_cuenta_inexistente` ... **ok**
- Resumen: `Ran 2 tests in 0.085s — OK`

### Tabla de casos de prueba

| # | Caso de prueba | Datos de entrada | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| 1 | Apertura de cuenta | Titular: `Ana López` | Se crea la cuenta `0001` con saldo `$0.00`. | Cuenta `0001` creada con saldo `$0.00`. | Aprobado |
| 2 | Depósito válido | Cuenta `0001`, Importe: `1000.00` | Saldo sube a `$1,000.00` y se registra 1 movimiento de Depósito. | Saldo actualizado a `$1,000.00` y movimiento registrado. | Aprobado |
| 3 | Retiro válido | Cuenta `0001`, Importe: `350.00` | Saldo baja a `$650.00` y se registra 1 movimiento de Retiro. | Saldo actualizado a `$650.00` y movimiento registrado. | Aprobado |
| 4 | Retiro con saldo insuficiente | Cuenta `0001`, Importe: `700.00` | Operación rechazada con mensaje claro; saldo sigue en `$650.00` y 2 movimientos. | Se mostró error de saldo insuficiente; saldo e historial intactos. | Aprobado |
| 5 | Depósito con importe inválido | Importes: `-50`, `0`, `10.123`, `abc` | Operación rechazada; saldo sigue en `$650.00` y 2 movimientos. | Se mostró error de importe inválido; saldo e historial intactos. | Aprobado |
| 6 | Persistencia tras reinicio | Cerrar y volver a abrir la app, buscar `0001` | Se conserva el titular, saldo `$650.00` y los 2 movimientos previos. | Datos recuperados intactos desde `banco.db`. | Aprobado |
| 7 | Retiro por el total disponible | Cuenta `0001`, Importe: `650.00` | Saldo queda en `$0.00` y se registra el 3er movimiento. | Saldo actualizado a `$0.00` y 3 movimientos en historial. | Aprobado |

---

## Evidencias de pruebas

### 1. Apertura de cuenta ($0.00)
![Apertura de cuenta](evidencias/01_apertura_cuenta.jpg)

### 2. Depósito de $1,000.00 y retiro de $350.00 ($650.00)
![Depósito y retiro](evidencias/02_deposito_y_retiro.jpg)

### 3. Validación de saldo insuficiente ($700.00)
![Error saldo insuficiente](evidencias/03_error_saldo_insuficiente.jpg)

### 4. Validación de importe inválido
![Error importe inválido](evidencias/04_error_importe_invalido.jpg)

### 5. Persistencia tras reiniciar la aplicación
![Persistencia](evidencias/05_persistencia_reinicio.jpg)

### 6. Retiro total ($650.00) dejando saldo en $0.00
![Retiro total](evidencias/06_retiro_total_cero.jpg)

### 7. Ejecución de pruebas automatizadas (`test_banco.py`)
![Pruebas automatizadas](evidencias/07_pruebas_unitarias.jpg)