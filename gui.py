from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from models import Cuenta, ErrorBancario
from services import ServicioBancario


class AplicacionBancaria:
    COLOR_FONDO = "#F4F6FA"
    COLOR_TARJETA = "#FFFFFF"
    COLOR_BORDE = "#D8DEE9"
    COLOR_PRIMARIO = "#2557A7"
    COLOR_PRIMARIO_ACTIVO = "#1D468A"
    COLOR_SECUNDARIO = "#F8FAFC"
    COLOR_TEXTO = "#1E293B"
    COLOR_TEXTO_SUAVE = "#475569"
    COLOR_EXITO = "#1E6F50"
    COLOR_ERROR = "#B91C1C"

    def __init__(self, root: tk.Tk, servicio: ServicioBancario) -> None:
        self._root = root
        self._servicio = servicio
        self._cuenta_actual: Cuenta | None = None

        self._configurar_ventana()
        self._configurar_estilos()
        self._construir_interfaz()
        self._recargar_lista_cuentas()

    def _configurar_ventana(self) -> None:
        self._root.title("Sistema bancario")
        self._root.geometry("820x600")
        self._root.configure(bg=self.COLOR_FONDO)

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self._root)
        estilo.theme_use("clam")

        estilo.configure(
            "Treeview",
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground=self.COLOR_TEXTO,
            rowheight=28,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        estilo.configure(
            "Treeview.Heading",
            background="#E8EEF6",
            foreground=self.COLOR_TEXTO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 6),
        )
        estilo.map("Treeview.Heading", background=[("active", "#DCE5F2")])
        estilo.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", self.COLOR_TEXTO)],
        )

    def _crear_tarjeta(self, padre: tk.Widget) -> tk.Frame:
        return tk.Frame(
            padre,
            bg=self.COLOR_TARJETA,
            highlightbackground=self.COLOR_BORDE,
            highlightthickness=1,
            padx=16,
            pady=14,
        )

    def _construir_interfaz(self) -> None:
        contenedor = tk.Frame(self._root, bg=self.COLOR_FONDO, padx=20, pady=16)
        contenedor.pack(fill="both", expand=True)

        tk.Label(
            contenedor,
            text="Operaciones bancarias",
            font=("Segoe UI", 18, "bold"),
            bg=self.COLOR_FONDO,
            fg=self.COLOR_TEXTO,
            anchor="w",
        ).pack(fill="x", pady=(0, 14))

        fila_superior = tk.Frame(contenedor, bg=self.COLOR_FONDO)
        fila_superior.pack(fill="x", pady=(0, 12))
        fila_superior.columnconfigure(0, weight=1, uniform="fila_sup")
        fila_superior.columnconfigure(1, weight=1, uniform="fila_sup")

        tarjeta_abrir = self._crear_tarjeta(fila_superior)
        tarjeta_abrir.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        tk.Label(
            tarjeta_abrir,
            text="Abrir cuenta",
            font=("Segoe UI", 12, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO,
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            tarjeta_abrir,
            text="Nombre del titular",
            font=("Segoe UI", 10),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO_SUAVE,
        ).pack(anchor="w", pady=(0, 4))

        self._entry_titular = tk.Entry(
            tarjeta_abrir,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
            highlightthickness=0,
        )
        self._entry_titular.pack(fill="x", ipady=5, pady=(0, 10))
        self._entry_titular.bind("<Return>", lambda _e: self._manejar_crear_cuenta())

        tk.Button(
            tarjeta_abrir,
            text="Crear cuenta",
            command=self._manejar_crear_cuenta,
            bg=self.COLOR_PRIMARIO,
            fg="#FFFFFF",
            activebackground=self.COLOR_PRIMARIO_ACTIVO,
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(anchor="w")

        tarjeta_consultar = self._crear_tarjeta(fila_superior)
        tarjeta_consultar.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        tk.Label(
            tarjeta_consultar,
            text="Consultar cuenta",
            font=("Segoe UI", 12, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO,
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            tarjeta_consultar,
            text="Número de cuenta",
            font=("Segoe UI", 10),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO_SUAVE,
        ).pack(anchor="w", pady=(0, 4))

        fila_busqueda = tk.Frame(tarjeta_consultar, bg=self.COLOR_TARJETA)
        fila_busqueda.pack(fill="x", pady=(0, 10))

        self._combo_cuenta = ttk.Combobox(fila_busqueda, font=("Segoe UI", 10))
        self._combo_cuenta.pack(side="left", fill="x", expand=True, ipady=3, padx=(0, 8))
        self._combo_cuenta.bind("<Return>", lambda _e: self._manejar_buscar_cuenta())
        self._combo_cuenta.bind(
            "<<ComboboxSelected>>", lambda _e: self._manejar_buscar_cuenta()
        )

        tk.Button(
            fila_busqueda,
            text="Buscar",
            command=self._manejar_buscar_cuenta,
            bg=self.COLOR_SECUNDARIO,
            fg=self.COLOR_TEXTO,
            activebackground="#E2E8F0",
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            bd=1,
            padx=16,
            pady=5,
            cursor="hand2",
        ).pack(side="right")

        self._lbl_titular = tk.Label(
            tarjeta_consultar,
            text="Titular: —",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO,
        )
        self._lbl_titular.pack(anchor="w")

        tarjeta_operaciones = self._crear_tarjeta(contenedor)
        tarjeta_operaciones.pack(fill="x", pady=(0, 12))

        bloque_saldo = tk.Frame(tarjeta_operaciones, bg=self.COLOR_TARJETA)
        bloque_saldo.pack(side="left", padx=(0, 36))

        tk.Label(
            bloque_saldo,
            text="Saldo disponible",
            font=("Segoe UI", 10),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO_SUAVE,
        ).pack(anchor="w")

        self._lbl_saldo = tk.Label(
            bloque_saldo,
            text="$0.00",
            font=("Segoe UI", 22, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO,
        )
        self._lbl_saldo.pack(anchor="w")

        bloque_importe = tk.Frame(tarjeta_operaciones, bg=self.COLOR_TARJETA)
        bloque_importe.pack(side="left", fill="x", expand=True)

        tk.Label(
            bloque_importe,
            text="Importe (MXN)",
            font=("Segoe UI", 10),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO_SUAVE,
        ).pack(anchor="w", pady=(0, 4))

        fila_importe = tk.Frame(bloque_importe, bg=self.COLOR_TARJETA)
        fila_importe.pack(fill="x")

        self._entry_importe = tk.Entry(
            fila_importe,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1,
            width=20,
        )
        self._entry_importe.pack(side="left", ipady=5, padx=(0, 10))

        tk.Button(
            fila_importe,
            text="Depositar",
            command=self._manejar_deposito,
            bg=self.COLOR_PRIMARIO,
            fg="#FFFFFF",
            activebackground=self.COLOR_PRIMARIO_ACTIVO,
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            fila_importe,
            text="Retirar",
            command=self._manejar_retiro,
            bg=self.COLOR_SECUNDARIO,
            fg=self.COLOR_TEXTO,
            activebackground="#E2E8F0",
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            bd=1,
            padx=18,
            pady=5,
            cursor="hand2",
        ).pack(side="left")

        tarjeta_historial = self._crear_tarjeta(contenedor)
        tarjeta_historial.pack(fill="both", expand=True, pady=(0, 10))

        tk.Label(
            tarjeta_historial,
            text="Historial de movimientos",
            font=("Segoe UI", 12, "bold"),
            bg=self.COLOR_TARJETA,
            fg=self.COLOR_TEXTO,
        ).pack(anchor="w", pady=(0, 10))

        contenedor_tabla = tk.Frame(tarjeta_historial, bg=self.COLOR_TARJETA)
        contenedor_tabla.pack(fill="both", expand=True)

        columnas = ("fecha", "operacion", "importe", "saldo")
        self._tabla = ttk.Treeview(
            contenedor_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )
        self._tabla.heading("fecha", text="Fecha y hora", anchor="w")
        self._tabla.heading("operacion", text="Operación", anchor="w")
        self._tabla.heading("importe", text="Importe (MXN)", anchor="e")
        self._tabla.heading("saldo", text="Saldo (MXN)", anchor="e")

        self._tabla.column("fecha", width=180, anchor="w")
        self._tabla.column("operacion", width=150, anchor="w")
        self._tabla.column("importe", width=160, anchor="e")
        self._tabla.column("saldo", width=160, anchor="e")

        barra_scroll = ttk.Scrollbar(
            contenedor_tabla, orient="vertical", command=self._tabla.yview
        )
        self._tabla.configure(yscrollcommand=barra_scroll.set)

        self._tabla.pack(side="left", fill="both", expand=True)
        barra_scroll.pack(side="right", fill="y")

        self._lbl_estado = tk.Label(
            contenedor,
            text="Última operación: sistema listo.",
            font=("Segoe UI", 9),
            bg=self.COLOR_FONDO,
            fg=self.COLOR_TEXTO_SUAVE,
            anchor="w",
        )
        self._lbl_estado.pack(fill="x")

    def _recargar_lista_cuentas(self) -> None:
        cuentas = self._servicio.listar_cuentas()
        self._combo_cuenta["values"] = cuentas

    def _mostrar_cuenta(self, cuenta: Cuenta) -> None:
        self._cuenta_actual = cuenta
        self._combo_cuenta.set(cuenta.numero_cuenta)
        self._lbl_titular.config(text=f"Titular: {cuenta.titular}")
        self._lbl_saldo.config(text=f"${cuenta.saldo:,.2f}")
        self._actualizar_historial(cuenta.numero_cuenta)

    def _actualizar_historial(self, numero_cuenta: str) -> None:
        for item in self._tabla.get_children():
            self._tabla.delete(item)

        movimientos = self._servicio.obtener_historial(numero_cuenta)
        for mov in movimientos:
            self._tabla.insert(
                "",
                "end",
                values=(
                    mov.fecha_hora,
                    mov.tipo,
                    f"${mov.importe:,.2f}",
                    f"${mov.saldo_resultante:,.2f}",
                ),
            )

    def _actualizar_estado(self, mensaje: str, es_error: bool = False) -> None:
        color = self.COLOR_ERROR if es_error else self.COLOR_EXITO
        self._lbl_estado.config(text=f"Última operación: {mensaje}", fg=color)

    def _manejar_crear_cuenta(self) -> None:
        nombre = self._entry_titular.get()
        try:
            cuenta = self._servicio.abrir_cuenta(nombre)
            self._entry_titular.delete(0, tk.END)
            self._recargar_lista_cuentas()
            self._mostrar_cuenta(cuenta)
            self._actualizar_estado(
                f"cuenta {cuenta.numero_cuenta} creada para {cuenta.titular}."
            )
            messagebox.showinfo(
                "Cuenta creada",
                f"Cuenta abierta correctamente.\n\n"
                f"Número de cuenta: {cuenta.numero_cuenta}\n"
                f"Titular: {cuenta.titular}\n"
                f"Saldo inicial: $0.00",
            )
        except ErrorBancario as err:
            self._actualizar_estado(str(err), es_error=True)
            messagebox.showerror("Error al crear cuenta", str(err))
        except Exception as err:
            self._actualizar_estado("error inesperado en el sistema.", es_error=True)
            messagebox.showerror("Error del sistema", f"Ocurrió un error: {err}")

    def _manejar_buscar_cuenta(self) -> None:
        numero = self._combo_cuenta.get()
        try:
            cuenta = self._servicio.buscar_cuenta(numero)
            self._mostrar_cuenta(cuenta)
            self._actualizar_estado(f"cuenta {cuenta.numero_cuenta} consultada.")
        except ErrorBancario as err:
            self._actualizar_estado(str(err), es_error=True)
            messagebox.showerror("Cuenta no encontrada", str(err))
        except Exception as err:
            self._actualizar_estado("error al consultar la cuenta.", es_error=True)
            messagebox.showerror("Error del sistema", f"Ocurrió un error: {err}")

    def _manejar_deposito(self) -> None:
        if self._cuenta_actual is None:
            msg = "Primero consulta o crea una cuenta para depositar."
            self._actualizar_estado(msg, es_error=True)
            messagebox.showwarning("Sin cuenta seleccionada", msg)
            return

        importe_texto = self._entry_importe.get()
        try:
            cuenta, _mov = self._servicio.depositar(
                self._cuenta_actual.numero_cuenta, importe_texto
            )
            self._entry_importe.delete(0, tk.END)
            self._mostrar_cuenta(cuenta)
            self._actualizar_estado("depósito registrado correctamente.")
        except ErrorBancario as err:
            self._actualizar_estado(str(err), es_error=True)
            messagebox.showerror("Depósito rechazado", str(err))
        except Exception as err:
            self._actualizar_estado("error al procesar el depósito.", es_error=True)
            messagebox.showerror("Error del sistema", f"Ocurrió un error: {err}")

    def _manejar_retiro(self) -> None:
        if self._cuenta_actual is None:
            msg = "Primero consulta o crea una cuenta para retirar."
            self._actualizar_estado(msg, es_error=True)
            messagebox.showwarning("Sin cuenta seleccionada", msg)
            return

        importe_texto = self._entry_importe.get()
        try:
            cuenta, _mov = self._servicio.retirar(
                self._cuenta_actual.numero_cuenta, importe_texto
            )
            self._entry_importe.delete(0, tk.END)
            self._mostrar_cuenta(cuenta)
            self._actualizar_estado("retiro registrado correctamente.")
        except ErrorBancario as err:
            self._actualizar_estado(str(err), es_error=True)
            messagebox.showerror("Retiro rechazado", str(err))
        except Exception as err:
            self._actualizar_estado("error al procesar el retiro.", es_error=True)
            messagebox.showerror("Error del sistema", f"Ocurrió un error: {err}")
