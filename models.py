from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


class ErrorBancario(Exception):
    pass


class TitularInvalidoError(ErrorBancario):
    pass


class MontoInvalidoError(ErrorBancario):
    pass


class CuentaNoEncontradaError(ErrorBancario):
    pass


class SaldoInsuficienteError(ErrorBancario):
    pass


@dataclass(frozen=True)
class Movimiento:
    id: int | None
    cuenta_id: int
    tipo: str
    importe: Decimal
    saldo_resultante: Decimal
    fecha_hora: str


class Cuenta:
    def __init__(
        self,
        cuenta_id: int,
        numero_cuenta: str,
        titular: str,
        saldo: Decimal = Decimal("0.00"),
        fecha_creacion: str = "",
    ) -> None:
        self._id = cuenta_id
        self._numero_cuenta = numero_cuenta
        self._titular = titular
        self._saldo = saldo.quantize(Decimal("0.01"))
        self._fecha_creacion = fecha_creacion

    @property
    def id(self) -> int:
        return self._id

    @property
    def numero_cuenta(self) -> str:
        return self._numero_cuenta

    @property
    def titular(self) -> str:
        return self._titular

    @property
    def saldo(self) -> Decimal:
        return self._saldo

    @property
    def fecha_creacion(self) -> str:
        return self._fecha_creacion

    def depositar(self, importe: Decimal) -> Decimal:
        if importe <= Decimal("0.00"):
            raise MontoInvalidoError("El importe a depositar debe ser mayor a $0.00.")
        self._saldo = (self._saldo + importe).quantize(Decimal("0.01"))
        return self._saldo

    def retirar(self, importe: Decimal) -> Decimal:
        if importe <= Decimal("0.00"):
            raise MontoInvalidoError("El importe a retirar debe ser mayor a $0.00.")
        if importe > self._saldo:
            raise SaldoInsuficienteError(
                f"Saldo insuficiente. Saldo disponible: ${self._saldo:,.2f}."
            )
        self._saldo = (self._saldo - importe).quantize(Decimal("0.01"))
        return self._saldo
