from __future__ import annotations

from decimal import Decimal
import sqlite3

from models import Cuenta, CuentaNoEncontradaError, Movimiento


class BancoRepositorio:
    def __init__(self, ruta_bd: str = "banco.db") -> None:
        self._ruta_bd = ruta_bd
        self.inicializar_bd()

    def _obtener_conexion(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._ruta_bd)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def inicializar_bd(self) -> None:
        conn = self._obtener_conexion()
        try:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS cuentas ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "numero_cuenta TEXT NOT NULL UNIQUE, "
                "titular TEXT NOT NULL, "
                "saldo TEXT NOT NULL DEFAULT '0.00', "
                "fecha_creacion TEXT NOT NULL);"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS movimientos ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "cuenta_id INTEGER NOT NULL, "
                "tipo TEXT NOT NULL CHECK(tipo IN ('Depósito', 'Retiro')), "
                "importe TEXT NOT NULL, "
                "saldo_resultante TEXT NOT NULL, "
                "fecha_hora TEXT NOT NULL, "
                "FOREIGN KEY (cuenta_id) REFERENCES cuentas(id) ON DELETE CASCADE);"
            )
            conn.commit()
        finally:
            conn.close()

    def crear_cuenta(self, titular: str, fecha_creacion: str) -> Cuenta:
        conn = self._obtener_conexion()
        try:
            conn.execute("BEGIN IMMEDIATE;")
            fila = conn.execute(
                "SELECT COALESCE(MAX(CAST(numero_cuenta AS INTEGER)), 0) AS ultimo FROM cuentas;"
            ).fetchone()
            siguiente_numero = f"{int(fila['ultimo']) + 1:04d}"

            cursor = conn.execute(
                "INSERT INTO cuentas (numero_cuenta, titular, saldo, fecha_creacion) "
                "VALUES (?, ?, ?, ?);",
                (siguiente_numero, titular, "0.00", fecha_creacion),
            )
            cuenta_id = cursor.lastrowid
            conn.commit()
            return Cuenta(
                cuenta_id=cuenta_id,
                numero_cuenta=siguiente_numero,
                titular=titular,
                saldo=Decimal("0.00"),
                fecha_creacion=fecha_creacion,
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def obtener_cuenta_por_numero(self, numero_cuenta: str) -> Cuenta | None:
        conn = self._obtener_conexion()
        try:
            fila = conn.execute(
                "SELECT id, numero_cuenta, titular, saldo, fecha_creacion "
                "FROM cuentas WHERE numero_cuenta = ?;",
                (numero_cuenta,),
            ).fetchone()
            if fila is None:
                return None
            return Cuenta(
                cuenta_id=fila["id"],
                numero_cuenta=fila["numero_cuenta"],
                titular=fila["titular"],
                saldo=Decimal(fila["saldo"]),
                fecha_creacion=fila["fecha_creacion"],
            )
        finally:
            conn.close()

    def listar_numeros_cuenta(self) -> list[str]:
        conn = self._obtener_conexion()
        try:
            filas = conn.execute(
                "SELECT numero_cuenta FROM cuentas ORDER BY id ASC;"
            ).fetchall()
            return [fila["numero_cuenta"] for fila in filas]
        finally:
            conn.close()

    def registrar_operacion(
        self,
        cuenta: Cuenta,
        tipo: str,
        importe: Decimal,
        fecha_hora: str,
    ) -> Movimiento:
        conn = self._obtener_conexion()
        try:
            conn.execute("BEGIN IMMEDIATE;")
            saldo_str = f"{cuenta.saldo:.2f}"
            importe_str = f"{importe:.2f}"

            cursor_update = conn.execute(
                "UPDATE cuentas SET saldo = ? WHERE id = ?;",
                (saldo_str, cuenta.id),
            )
            if cursor_update.rowcount != 1:
                raise CuentaNoEncontradaError(
                    f"No se encontró la cuenta {cuenta.numero_cuenta}."
                )

            cursor_mov = conn.execute(
                "INSERT INTO movimientos (cuenta_id, tipo, importe, saldo_resultante, fecha_hora) "
                "VALUES (?, ?, ?, ?, ?);",
                (cuenta.id, tipo, importe_str, saldo_str, fecha_hora),
            )
            conn.commit()
            return Movimiento(
                id=cursor_mov.lastrowid,
                cuenta_id=cuenta.id,
                tipo=tipo,
                importe=importe.quantize(Decimal("0.01")),
                saldo_resultante=cuenta.saldo,
                fecha_hora=fecha_hora,
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def obtener_movimientos(self, cuenta_id: int) -> list[Movimiento]:
        conn = self._obtener_conexion()
        try:
            filas = conn.execute(
                "SELECT id, cuenta_id, tipo, importe, saldo_resultante, fecha_hora "
                "FROM movimientos WHERE cuenta_id = ? ORDER BY id ASC;",
                (cuenta_id,),
            ).fetchall()
            return [
                Movimiento(
                    id=fila["id"],
                    cuenta_id=fila["cuenta_id"],
                    tipo=fila["tipo"],
                    importe=Decimal(fila["importe"]),
                    saldo_resultante=Decimal(fila["saldo_resultante"]),
                    fecha_hora=fila["fecha_hora"],
                )
                for fila in filas
            ]
        finally:
            conn.close()
