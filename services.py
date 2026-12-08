from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
import re

from database import BancoRepositorio
from models import (
    Cuenta,
    CuentaNoEncontradaError,
    MontoInvalidoError,
    Movimiento,
    TitularInvalidoError,
)


class ServicioBancario:
    _PATRON_PALABRA_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü'\-]+$")
    _PATRON_IMPORTE = re.compile(r"^-?\d+(\.\d+)?$")

    def __init__(self, repositorio: BancoRepositorio) -> None:
        self._repositorio = repositorio

    @classmethod
    def validar_titular(cls, nombre_titular: str) -> str:
        nombre_limpio = " ".join(nombre_titular.strip().split())
        if not nombre_limpio:
            raise TitularInvalidoError("Ingresa el nombre completo del titular.")

        palabras = nombre_limpio.split(" ")
        if len(palabras) < 2:
            raise TitularInvalidoError(
                "El nombre debe estar completo (al menos nombre y apellido)."
            )

        for palabra in palabras:
            if len(palabra) < 2 or not cls._PATRON_PALABRA_NOMBRE.match(palabra):
                raise TitularInvalidoError(
                    "El nombre del titular solo puede contener letras y espacios."
                )
        return nombre_limpio

    @classmethod
    def validar_importe(cls, texto_importe: str) -> Decimal:
        texto = texto_importe.strip()
        if not texto:
            raise MontoInvalidoError("Ingresa un importe para realizar la operación.")

        if not cls._PATRON_IMPORTE.match(texto):
            raise MontoInvalidoError(
                "Importe inválido. Usa solo números positivos (ejemplo: 1000 o 350.50)."
            )

        if "." in texto and len(texto.split(".")[1]) > 2:
            raise MontoInvalidoError("El importe solo puede tener hasta dos decimales.")

        try:
            monto = Decimal(texto)
        except InvalidOperation as exc:
            raise MontoInvalidoError("El formato del importe no es válido.") from exc

        if monto <= Decimal("0.00"):
            raise MontoInvalidoError("El importe debe ser mayor a $0.00.")

        return monto.quantize(Decimal("0.01"))

    @staticmethod
    def _normalizar_numero_cuenta(numero_cuenta: str) -> str:
        numero = numero_cuenta.strip()
        if not numero:
            raise CuentaNoEncontradaError("Ingresa un número de cuenta.")
        if numero.isdigit() and len(numero) < 4:
            return numero.zfill(4)
        return numero

    @staticmethod
    def _fecha_actual() -> str:
        return datetime.now().strftime("%d/%m/%Y %H:%M")

    def abrir_cuenta(self, nombre_titular: str) -> Cuenta:
        titular_valido = self.validar_titular(nombre_titular)
        return self._repositorio.crear_cuenta(titular_valido, self._fecha_actual())

    def buscar_cuenta(self, numero_cuenta: str) -> Cuenta:
        numero_normalizado = self._normalizar_numero_cuenta(numero_cuenta)
        cuenta = self._repositorio.obtener_cuenta_por_numero(numero_normalizado)
        if cuenta is None:
            raise CuentaNoEncontradaError(
                f"No existe una cuenta con el número '{numero_normalizado}'."
            )
        return cuenta

    def listar_cuentas(self) -> list[str]:
        return self._repositorio.listar_numeros_cuenta()

    def depositar(self, numero_cuenta: str, texto_importe: str) -> tuple[Cuenta, Movimiento]:
        cuenta = self.buscar_cuenta(numero_cuenta)
        importe = self.validar_importe(texto_importe)
        cuenta.depositar(importe)
        movimiento = self._repositorio.registrar_operacion(
            cuenta=cuenta,
            tipo="Depósito",
            importe=importe,
            fecha_hora=self._fecha_actual(),
        )
        return cuenta, movimiento

    def retirar(self, numero_cuenta: str, texto_importe: str) -> tuple[Cuenta, Movimiento]:
        cuenta = self.buscar_cuenta(numero_cuenta)
        importe = self.validar_importe(texto_importe)
        cuenta.retirar(importe)
        movimiento = self._repositorio.registrar_operacion(
            cuenta=cuenta,
            tipo="Retiro",
            importe=importe,
            fecha_hora=self._fecha_actual(),
        )
        return cuenta, movimiento

    def obtener_historial(self, numero_cuenta: str) -> list[Movimiento]:
        cuenta = self.buscar_cuenta(numero_cuenta)
        return self._repositorio.obtener_movimientos(cuenta.id)
