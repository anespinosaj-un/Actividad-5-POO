import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

FORMATO_FECHA = "%d/%m/%Y"

def leer_fecha(texto):
    """Convierte 'dd/mm/aaaa' en date. Lanza ValueError si el formato es inválido."""
    return datetime.strptime(texto.strip(), FORMATO_FECHA).date()

def moneda(valor):
    return f"${valor:,.0f}"

class Huesped:
    def __init__(self, nombre, apellidos, documento, fecha_ingreso):
        self.nombre = nombre
        self.apellidos = apellidos
        self.documento = documento
        self.fecha_ingreso = fecha_ingreso

class Habitacion:
    def __init__(self, numero, precio_dia):
        self.numero = numero
        self.precio_dia = precio_dia
        self.huesped = None

    @property
    def disponible(self):
        return self.huesped is None

    def ocupar(self, huesped):
        self.huesped = huesped

    def liberar(self):
        self.huesped = None

    def calcular_dias(self, fecha_salida):
        return (fecha_salida - self.huesped.fecha_ingreso).days

    def calcular_total(self, fecha_salida):
        return self.calcular_dias(fecha_salida) * self.precio_dia

class Hotel:
    def __init__(self):
        # Habitaciones 1-5: $120.000 por día; 6-10: $160.000 por día
        self.habitaciones = [Habitacion(n, 120000 if n <= 5 else 160000)
                             for n in range(1, 11)]

    def buscar_habitacion(self, numero):
        for h in self.habitaciones:
            if h.numero == numero:
                return h
        return None

def leer_numero_habitacion(texto, hotel, parent):
    """Valida el número ingresado; devuelve la Habitacion o None (mostrando el error)."""
    try:
        numero = int(texto)
    except ValueError:
        messagebox.showerror("Error", "Ingrese un número de habitación válido.", parent=parent)
        return None
    habitacion = hotel.buscar_habitacion(numero)
    if habitacion is None:
        messagebox.showerror("Error", "La habitación no existe (1 a 10).", parent=parent)
    return habitacion

class VentanaConsulta(tk.Toplevel):
    def __init__(self, master, hotel):
        super().__init__(master)
        self.hotel = hotel
        self.title("Consultar habitaciones")
        self.geometry("480x420")

        columnas = ("numero", "precio", "estado")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", height=10)
        self.tabla.heading("numero", text="Habitación")
        self.tabla.heading("precio", text="Precio por día")
        self.tabla.heading("estado", text="Estado")
        for c in columnas:
            self.tabla.column(c, anchor="center", width=140)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabla.bind("<<TreeviewSelect>>", self.al_seleccionar)

        inferior = ttk.Frame(self, padding=10)
        inferior.pack(fill="x")
        ttk.Label(inferior, text="Número de habitación a ocupar:").grid(row=0, column=0, padx=5)
        self.var_numero = tk.StringVar()
        ttk.Entry(inferior, textvariable=self.var_numero, width=6).grid(row=0, column=1, padx=5)
        ttk.Button(inferior, text="Ocupar", command=self.ocupar).grid(row=0, column=2, padx=5)

        self.refrescar()

    def refrescar(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for h in self.hotel.habitaciones:
            estado = "Disponible" if h.disponible else "No disponible"
            self.tabla.insert("", tk.END, values=(h.numero, moneda(h.precio_dia), estado))

    def al_seleccionar(self, _evento):
        seleccion = self.tabla.selection()
        if seleccion:
            self.var_numero.set(self.tabla.item(seleccion[0])["values"][0])

    def ocupar(self):
        habitacion = leer_numero_habitacion(self.var_numero.get(), self.hotel, self)
        if habitacion is None:
            return
        if not habitacion.disponible:
            messagebox.showerror("Error", f"La habitación {habitacion.numero} ya está ocupada.",
                                 parent=self)
            return
        VentanaRegistroHuesped(self, habitacion, self.refrescar)

class VentanaRegistroHuesped(tk.Toplevel):
    def __init__(self, master, habitacion, al_registrar):
        super().__init__(master)
        self.habitacion = habitacion
        self.al_registrar = al_registrar
        self.title(f"Registro de huésped - Habitación {habitacion.numero}")
        self.resizable(False, False)

        self.var_fecha = tk.StringVar(value=datetime.now().strftime(FORMATO_FECHA))
        self.var_nombre = tk.StringVar()
        self.var_apellidos = tk.StringVar()
        self.var_documento = tk.StringVar()

        marco = ttk.Frame(self, padding=15)
        marco.grid()
        campos = [("Fecha de ingreso (dd/mm/aaaa):", self.var_fecha),
                  ("Nombre:", self.var_nombre),
                  ("Apellidos:", self.var_apellidos),
                  ("Número de documento:", self.var_documento)]
        for i, (texto, var) in enumerate(campos):
            ttk.Label(marco, text=texto).grid(row=i, column=0, sticky="w", pady=4)
            ttk.Entry(marco, textvariable=var, width=25).grid(row=i, column=1, padx=(8, 0))

        botones = ttk.Frame(marco)
        botones.grid(row=len(campos), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(botones, text="Registrar", command=self.registrar).pack(side="left", padx=5)
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side="left", padx=5)

    def registrar(self):
        nombre = self.var_nombre.get().strip()
        apellidos = self.var_apellidos.get().strip()
        documento = self.var_documento.get().strip()
        texto_fecha = self.var_fecha.get().strip()

        if not (texto_fecha and nombre and apellidos and documento):
            messagebox.showerror("Error", "Todos los campos son obligatorios.", parent=self)
            return
        if not documento.isdigit():
            messagebox.showerror("Error", "El documento debe contener solo números.", parent=self)
            return
        try:
            fecha = leer_fecha(texto_fecha)
        except ValueError:
            messagebox.showerror("Error", "Fecha inválida. Use el formato dd/mm/aaaa.", parent=self)
            return

        self.habitacion.ocupar(Huesped(nombre, apellidos, documento, fecha))
        messagebox.showinfo("Registro exitoso",
                            f"Huésped registrado en la habitación {self.habitacion.numero}.",
                            parent=self)
        self.al_registrar()
        self.destroy()



class VentanaSalida(tk.Toplevel):
    def __init__(self, master, hotel):
        super().__init__(master)
        self.hotel = hotel
        self.title("Salida de huéspedes")
        self.resizable(False, False)

        self.var_numero = tk.StringVar()
        marco = ttk.Frame(self, padding=15)
        marco.grid()
        ttk.Label(marco, text="Número de habitación a entregar:").grid(row=0, column=0, pady=4)
        ttk.Entry(marco, textvariable=self.var_numero, width=8).grid(row=0, column=1, padx=8)
        ttk.Button(marco, text="Continuar", command=self.continuar).grid(
            row=1, column=0, columnspan=2, pady=(10, 0))

    def continuar(self):
        habitacion = leer_numero_habitacion(self.var_numero.get(), self.hotel, self)
        if habitacion is None:
            return
        if habitacion.disponible:
            messagebox.showerror("Error", f"La habitación {habitacion.numero} no está ocupada.",
                                 parent=self)
            return
        VentanaDetalleSalida(self.master, habitacion)
        self.destroy()

class VentanaDetalleSalida(tk.Toplevel):
    def __init__(self, master, habitacion):
        super().__init__(master)
        self.habitacion = habitacion
        self.fecha_salida = None
        self.title(f"Salida - Habitación {habitacion.numero}")
        self.resizable(False, False)

        h = habitacion.huesped
        marco = ttk.Frame(self, padding=15)
        marco.grid()

        datos = [("Habitación:", str(habitacion.numero)),
                 ("Huésped:", f"{h.nombre} {h.apellidos}"),
                 ("Documento:", h.documento),
                 ("Fecha de ingreso:", h.fecha_ingreso.strftime(FORMATO_FECHA)),
                 ("Precio por día:", moneda(habitacion.precio_dia))]
        for i, (etiqueta, valor) in enumerate(datos):
            ttk.Label(marco, text=etiqueta).grid(row=i, column=0, sticky="w", pady=2)
            ttk.Label(marco, text=valor, font=("Arial", 10, "bold")).grid(
                row=i, column=1, sticky="w", padx=(8, 0))

        fila = len(datos)
        ttk.Label(marco, text="Fecha de salida (dd/mm/aaaa):").grid(
            row=fila, column=0, sticky="w", pady=(10, 2))
        self.var_salida = tk.StringVar()
        self.var_salida.trace_add("write", self.reiniciar_botones)
        ttk.Entry(marco, textvariable=self.var_salida, width=14).grid(
            row=fila, column=1, sticky="w", padx=(8, 0), pady=(10, 2))

        ttk.Button(marco, text="Validar fecha", command=self.validar_fecha).grid(
            row=fila + 1, column=0, columnspan=2, pady=4)

        self.btn_calcular = ttk.Button(marco, text="Calcular valor", state="disabled",
                                       command=self.calcular)
        self.btn_calcular.grid(row=fila + 2, column=0, columnspan=2, pady=4)

        self.lbl_resultado = ttk.Label(marco, text="", font=("Arial", 10, "bold"))
        self.lbl_resultado.grid(row=fila + 3, column=0, columnspan=2, pady=4)

        self.btn_registrar = ttk.Button(marco, text="Registrar salida", state="disabled",
                                        command=self.registrar_salida)
        self.btn_registrar.grid(row=fila + 4, column=0, columnspan=2, pady=(6, 0))

    def reiniciar_botones(self, *_):
        """Si el usuario cambia la fecha, debe validarla de nuevo."""
        self.fecha_salida = None
        self.btn_calcular.config(state="disabled")
        self.btn_registrar.config(state="disabled")
        self.lbl_resultado.config(text="")

    def validar_fecha(self):
        try:
            fecha = leer_fecha(self.var_salida.get())
        except ValueError:
            messagebox.showerror("Error", "Fecha inválida. Use el formato dd/mm/aaaa.", parent=self)
            return
        if fecha <= self.habitacion.huesped.fecha_ingreso:
            messagebox.showerror("Error", "La fecha de salida debe ser mayor a la fecha de ingreso.",
                                 parent=self)
            return
        self.fecha_salida = fecha
        self.btn_calcular.config(state="normal")
        messagebox.showinfo("Fecha válida", "Ahora puede calcular el valor del alojamiento.",
                            parent=self)

    def calcular(self):
        dias = self.habitacion.calcular_dias(self.fecha_salida)
        total = self.habitacion.calcular_total(self.fecha_salida)
        self.lbl_resultado.config(text=f"Noches: {dias}   |   Total a pagar: {moneda(total)}")
        self.btn_registrar.config(state="normal")

    def registrar_salida(self):
        self.habitacion.liberar()
        messagebox.showinfo("Salida registrada",
                            f"La habitación {self.habitacion.numero} quedó disponible.",
                            parent=self)
        self.destroy()



class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel - Gestión de huéspedes")
        self.geometry("420x220")
        self.hotel = Hotel()

        barra = tk.Menu(self)
        self.config(menu=barra)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Consultar habitaciones",
                         command=lambda: VentanaConsulta(self, self.hotel))
        menu.add_command(label="Salida de huéspedes",
                         command=lambda: VentanaSalida(self, self.hotel))
        menu.add_separator()
        menu.add_command(label="Salir", command=self.destroy)
        barra.add_cascade(label="Menú", menu=menu)

        ttk.Label(self, text="Bienvenido al sistema del hotel",
                  font=("Arial", 13)).pack(expand=True)

if __name__ == "__main__":
    VentanaPrincipal().mainloop()
