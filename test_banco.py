from __future__ import annotations

from decimal import Decimal
import os
import tempfile
import unittest

from database import BancoRepositorio
from models import (
    CuentaNoEncontradaError,
    MontoInvalidoError,
    SaldoInsuficienteError,
    TitularInvalidoError,
)
from services import ServicioBancario


class PruebasSistemaBancario(unittest.TestCase):
    def setUp(self) -> None:
        self._dir_temp = tempfile.TemporaryDirectory()
        self._ruta_bd = os.path.join(self._dir_temp.name, "test_banco.db")
        self.repo = BancoRepositorio(self._ruta_bd)
        self.servicio = ServicioBancario(self.repo)

    def tearDown(self) -> None:
        self._dir_temp.cleanup()

    def test_flujo_minimo_y_persistencia(self) -> None:
        cuenta = self.servicio.abrir_cuenta("Ana López")
        self.assertEqual(cuenta.numero_cuenta, "0001")
        self.assertEqual(cuenta.saldo, Decimal("0.00"))

        cuenta, mov_dep = self.servicio.depositar("0001", "1000.00")
        self.assertEqual(cuenta.saldo, Decimal("1000.00"))
        self.assertEqual(mov_dep.tipo, "Depósito")

        cuenta, mov_ret = self.servicio.retirar("0001", "350.00")
        self.assertEqual(cuenta.saldo, Decimal("650.00"))
        self.assertEqual(mov_ret.tipo, "Retiro")

        with self.assertRaises(SaldoInsuficienteError):
            self.servicio.retirar("0001", "700.00")

        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo, Decimal("650.00"))
        self.assertEqual(len(self.servicio.obtener_historial("0001")), 2)

        for invalido in ("", "-50", "0", "0.00", "10.123", "abc"):
            with self.assertRaises(MontoInvalidoError):
                self.servicio.depositar("0001", invalido)

        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo, Decimal("650.00"))
        self.assertEqual(len(self.servicio.obtener_historial("0001")), 2)

        nuevo_repo = BancoRepositorio(self._ruta_bd)
        nuevo_servicio = ServicioBancario(nuevo_repo)

        cuenta_reinicio = nuevo_servicio.buscar_cuenta("0001")
        historial_reinicio = nuevo_servicio.obtener_historial("0001")
        self.assertEqual(cuenta_reinicio.titular, "Ana López")
        self.assertEqual(cuenta_reinicio.saldo, Decimal("650.00"))
        self.assertEqual(len(historial_reinicio), 2)

        cuenta_final, _ = nuevo_servicio.retirar("0001", "650.00")
        self.assertEqual(cuenta_final.saldo, Decimal("0.00"))
        self.assertEqual(len(nuevo_servicio.obtener_historial("0001")), 3)

    def test_validaciones_titular_y_cuenta_inexistente(self) -> None:
        with self.assertRaises(TitularInvalidoError):
            self.servicio.abrir_cuenta("Ana")

        with self.assertRaises(CuentaNoEncontradaError):
            self.servicio.buscar_cuenta("9999")


if __name__ == "__main__":
    unittest.main(verbosity=2)
