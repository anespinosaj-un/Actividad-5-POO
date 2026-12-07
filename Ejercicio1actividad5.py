import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class Empleado:
    def __init__(self, nombre, apellidos, cargo, genero, salario_dia,
                 dias_trabajados, otros_ingresos, pagos_salud, aporte_pensiones):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        self.salario_dia = salario_dia
        self.dias_trabajados = dias_trabajados
        self.otros_ingresos = otros_ingresos
        self.pagos_salud = pagos_salud
        self.aporte_pensiones = aporte_pensiones

    def calcular_sueldo_mensual(self):
        return (self.dias_trabajados * self.salario_dia
                + self.otros_ingresos
                - self.pagos_salud
                - self.aporte_pensiones)

class Nomina:
    """Almacena los empleados y realiza los cálculos y el guardado."""

    def __init__(self):
        self.empleados = []

    def agregar_empleado(self, empleado):
        self.empleados.append(empleado)

    def calcular_total_nomina(self):
        return sum(e.calcular_sueldo_mensual() for e in self.empleados)

    def guardar_archivo(self, carpeta):
        ruta = os.path.join(carpeta, "Nómina.txt")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("NÓMINA DE EMPLEADOS\n")
            f.write("=" * 50 + "\n\n")
            for i, e in enumerate(self.empleados, start=1):
                f.write(f"Empleado {i}\n")
                f.write(f"  Nombre: {e.nombre}\n")
                f.write(f"  Apellidos: {e.apellidos}\n")
                f.write(f"  Cargo: {e.cargo}\n")
                f.write(f"  Género: {e.genero}\n")
                f.write(f"  Salario por día: {e.salario_dia:,.2f}\n")
                f.write(f"  Días trabajados: {e.dias_trabajados}\n")
                f.write(f"  Otros ingresos: {e.otros_ingresos:,.2f}\n")
                f.write(f"  Pagos por salud: {e.pagos_salud:,.2f}\n")
                f.write(f"  Aporte pensiones: {e.aporte_pensiones:,.2f}\n")
                f.write(f"  Sueldo mensual: {e.calcular_sueldo_mensual():,.2f}\n\n")
            f.write("=" * 50 + "\n")
            f.write(f"TOTAL NÓMINA DE LA EMPRESA: {self.calcular_total_nomina():,.2f}\n")
        return ruta

class VentanaAgregarEmpleado(tk.Toplevel):
    def __init__(self, master, nomina):
        super().__init__(master)
        self.nomina = nomina
        self.title("Agregar empleado")
        self.resizable(False, False)

        self.var_nombre = tk.StringVar()
        self.var_apellidos = tk.StringVar()
        self.var_masculino = tk.BooleanVar()
        self.var_femenino = tk.BooleanVar()
        self.var_salario = tk.StringVar()
        self.var_dias = tk.IntVar(value=1)
        self.var_otros = tk.StringVar(value="0")
        self.var_salud = tk.StringVar(value="0")
        self.var_pensiones = tk.StringVar(value="0")

        marco = ttk.Frame(self, padding=15)
        marco.grid()

        fila = 0
        ttk.Label(marco, text="Nombre:").grid(row=fila, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.var_nombre, width=28).grid(row=fila, column=1)

        fila += 1
        ttk.Label(marco, text="Apellidos:").grid(row=fila, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.var_apellidos, width=28).grid(row=fila, column=1)

        fila += 1
        ttk.Label(marco, text="Cargo:").grid(row=fila, column=0, sticky="nw", pady=3)
        self.lista_cargo = tk.Listbox(marco, height=3, exportselection=False, width=26)
        for cargo in ("Directivo", "Estratégico", "Operativo"):
            self.lista_cargo.insert(tk.END, cargo)
        self.lista_cargo.grid(row=fila, column=1, sticky="w")

        fila += 1
        ttk.Label(marco, text="Género:").grid(row=fila, column=0, sticky="w", pady=3)
        marco_genero = ttk.Frame(marco)
        marco_genero.grid(row=fila, column=1, sticky="w")
        ttk.Checkbutton(marco_genero, text="Masculino", variable=self.var_masculino,
                        command=lambda: self.var_femenino.set(False)).pack(side="left")
        ttk.Checkbutton(marco_genero, text="Femenino", variable=self.var_femenino,
                        command=lambda: self.var_masculino.set(False)).pack(side="left", padx=10)

        fila += 1
        ttk.Label(marco, text="Salario por día:").grid(row=fila, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.var_salario, width=28).grid(row=fila, column=1)

        fila += 1
        ttk.Label(marco, text="Días trabajados (1-31):").grid(row=fila, column=0, sticky="w", pady=3)
        tk.Spinbox(marco, from_=1, to=31, textvariable=self.var_dias, width=8).grid(
            row=fila, column=1, sticky="w")

        fila += 1
        ttk.Label(marco, text="Otros ingresos:").grid(row=fila, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.var_otros, width=28).grid(row=fila, column=1)

        fila += 1
        ttk.Label(marco, text="Pagos por salud:").grid(row=fila, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.var_salud, width=28).grid(row=fila, column=1)

        fila += 1
        ttk.Label(marco, text="Aporte pensiones:").grid(row=fila, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.var_pensiones, width=28).grid(row=fila, column=1)

        fila += 1
        botones = ttk.Frame(marco)
        botones.grid(row=fila, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(botones, text="Guardar", command=self.guardar).pack(side="left", padx=5)
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side="left", padx=5)

    def guardar(self):
        nombre = self.var_nombre.get().strip()
        apellidos = self.var_apellidos.get().strip()
        seleccion = self.lista_cargo.curselection()

        if not nombre or not apellidos:
            messagebox.showwarning("Datos incompletos", "Ingrese nombre y apellidos.", parent=self)
            return
        if not seleccion:
            messagebox.showwarning("Datos incompletos", "Seleccione un cargo.", parent=self)
            return
        if self.var_masculino.get():
            genero = "Masculino"
        elif self.var_femenino.get():
            genero = "Femenino"
        else:
            messagebox.showwarning("Datos incompletos", "Seleccione el género.", parent=self)
            return

        try:
            salario = float(self.var_salario.get())
            otros = float(self.var_otros.get())
            salud = float(self.var_salud.get())
            pensiones = float(self.var_pensiones.get())
            dias = int(self.var_dias.get())
        except (ValueError, tk.TclError):
            messagebox.showerror("Error", "Verifique que los valores numéricos sean válidos.",
                                 parent=self)
            return

        if not 1 <= dias <= 31:
            messagebox.showerror("Error", "Los días trabajados deben estar entre 1 y 31.",
                                 parent=self)
            return

        empleado = Empleado(nombre, apellidos, self.lista_cargo.get(seleccion[0]), genero,
                            salario, dias, otros, salud, pensiones)
        self.nomina.agregar_empleado(empleado)
        messagebox.showinfo("Éxito", "Empleado agregado correctamente.", parent=self)
        self.destroy()

class VentanaNomina(tk.Toplevel):
    def __init__(self, master, nomina):
        super().__init__(master)
        self.title("Nómina de empleados")
        self.geometry("560x340")

        columnas = ("nombres", "apellidos", "sueldo")
        tabla = ttk.Treeview(self, columns=columnas, show="headings")
        tabla.heading("nombres", text="Nombres")
        tabla.heading("apellidos", text="Apellidos")
        tabla.heading("sueldo", text="Sueldo mensual")
        tabla.column("sueldo", anchor="e")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        for e in nomina.empleados:
            tabla.insert("", tk.END, values=(e.nombre, e.apellidos,
                                             f"{e.calcular_sueldo_mensual():,.2f}"))

        ttk.Label(self, text=f"Total nómina de la empresa: {nomina.calcular_total_nomina():,.2f}",
                  font=("Arial", 11, "bold")).pack(pady=(0, 10))

class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Nómina")
        self.geometry("420x220")
        self.nomina = Nomina()

        barra = tk.Menu(self)
        self.config(menu=barra)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Agregar empleado", command=self.abrir_agregar)
        menu.add_command(label="Calcular nómina", command=self.abrir_nomina)
        menu.add_command(label="Guardar archivo", command=self.guardar_archivo)
        menu.add_separator()
        menu.add_command(label="Salir", command=self.destroy)
        barra.add_cascade(label="Menú", menu=menu)

        ttk.Label(self, text="Bienvenido al sistema de nómina",
                  font=("Arial", 13)).pack(expand=True)

    def abrir_agregar(self):
        VentanaAgregarEmpleado(self, self.nomina)

    def abrir_nomina(self):
        if not self.nomina.empleados:
            messagebox.showinfo("Nómina", "Aún no hay empleados ingresados.")
            return
        VentanaNomina(self, self.nomina)

    def guardar_archivo(self):
        if not self.nomina.empleados:
            messagebox.showinfo("Guardar", "Aún no hay empleados para guardar.")
            return
        carpeta = filedialog.askdirectory(title="Seleccione la carpeta de destino")
        if carpeta:
            ruta = self.nomina.guardar_archivo(carpeta)
            messagebox.showinfo("Guardado", f"Archivo generado en:\n{ruta}")

if __name__ == "__main__":
    VentanaPrincipal().mainloop()
