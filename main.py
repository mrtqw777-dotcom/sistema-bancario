from __future__ import annotations

import os
import tkinter as tk

from database import BancoRepositorio
from gui import AplicacionBancaria
from services import ServicioBancario


def main() -> None:
    carpeta_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_bd = os.path.join(carpeta_actual, "banco.db")

    repositorio = BancoRepositorio(ruta_bd)
    servicio = ServicioBancario(repositorio)

    root = tk.Tk()
    AplicacionBancaria(root, servicio)
    root.mainloop()


if __name__ == "__main__":
    main()
