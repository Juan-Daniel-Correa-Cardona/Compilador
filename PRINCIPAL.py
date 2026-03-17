import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk, messagebox
from JONATHAN import AnalisisLexico
from test_analizador import SintacticoRetroceso
from test_analizador import mostrar_prints_en_ventana

def armar_tabla_con_referencia(tokens_tipo):
    tabla_final = []
    usados = set()
    for i in range(len(tokens_tipo)):
        token, tipo, renglon = tokens_tipo[i]
        clave = (token, tipo)
        if clave in usados:
            continue 
        referencias = set()
        for j in range(i+1, len(tokens_tipo)):
            token2, tipo2, renglon2 = tokens_tipo[j]
            if token2 == token and tipo2 == tipo and renglon2 != renglon:
                referencias.add(renglon2)
        usados.add(clave)
        referencia_txt = ", ".join(str(r) for r in sorted(referencias)) if referencias else ""
        tabla_final.append((token, tipo, renglon, referencia_txt))
    return tabla_final

class CompiladorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Compilador 'Los chicos buenos'")
        self.root.geometry("1425x950+200+20")
        self.root.config(bg="#e9edf5")

        # Banner superior
        banner = tk.Frame(root, bg="#22459b", height=70)
        banner.pack(fill="x")
        tk.Label(
            banner, text="Compilador 'Los chicos buenos'",
            bg="#22459b", fg="white",
            font=("Segoe UI", 28, "bold")
        ).pack(expand=True)

      
        main_panel = tk.Frame(root, bg="#e9edf5", bd=3, relief="ridge", padx=16, pady=14, height=420)
        main_panel.pack(padx=32, pady=(10,8), fill="both", expand=True)
        main_panel.pack_propagate(False)

        
        top_frame = tk.Frame(main_panel, bg="#d4e2f6")
        top_frame.pack(fill="x", pady=(0, 7))
        instrucciones = (
            "Ingrese el código fuente de su lenguaje personalizado de dos formas:\n"
            "  1. Captura directa\n"
            "  2. Cargar un archivo .txt"
        )
        tk.Label(
            top_frame, text=instrucciones,
            bg="#d4e2f6", fg="#22459b", font=("Segoe UI", 12, "bold"),
            anchor="w", justify="left", padx=10, pady=5
        ).pack(side=tk.LEFT, fill="x", expand=True)

        
        btns_frame = tk.Frame(top_frame, bg="#d4e2f6")
        btns_frame.pack(side=tk.RIGHT, padx=0)
        style_btn = {
            "font": ("Segoe UI", 11, "bold"),
            "relief": "flat", "bd": 0, "padx": 13, "pady": 2
        }
        tk.Button(btns_frame, text="📂 Cargar Archivo", bg="#3984d1", fg="white",
                  activebackground="#346ab3", activeforeground="white",
                  command=self.cargar_archivo, **style_btn, width=20).pack(side=tk.LEFT, padx=12, pady=2)
        tk.Button(btns_frame, text="🧹 Limpiar", bg="#e76c44", fg="white",
                  activebackground="#c45a38", activeforeground="white",
                  command=self.limpiar_texto, **style_btn, width=20).pack(side=tk.LEFT, padx=12, pady=2)


        text_frame = tk.Frame(main_panel, bg="#e9edf5")
        text_frame.pack(pady=6, expand=True, fill="both")

        self.line_numbers = tk.Text(
            text_frame, width=4, padx=4, takefocus=0, border=0,
            background="#e4e6eb", foreground="#22459b",
            font=("Consolas", 12), state=tk.DISABLED, relief="flat"
        )
        self.line_numbers.pack(side="left", fill="y")

        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        self.text_area = tk.Text(
            text_frame, width=12, height=3,
            font=("Consolas", 12), bg="#fcfcfd", bd=2, relief="flat",
            yscrollcommand=scrollbar.set
        )
        self.text_area.pack(side="left", expand=True, fill="both")
        scrollbar.config(command=self._on_scroll)

        
        self.text_area.bind('<KeyRelease>', self._update_line_numbers)
        self.text_area.bind('<MouseWheel>', self._on_mousewheel)     
        self.text_area.bind('<Configure>', self._update_line_numbers)
  

        self.analisis_frame = tk.Frame(main_panel, bg="#e9edf5")
        self.analisis_frame.pack(fill="x", pady=(30, 5))
        tk.Button(
            self.analisis_frame, text="🧐 Léxico", width=20,
            font=("Segoe UI", 11, "bold"), bg="#b2ebc5", fg="#285642",
            activebackground="#8ad9a6", activeforeground="#285642",
            command=self.analizar_lexico, padx=8, pady=4
        ).pack(side=tk.LEFT, padx=10, pady=2)
       
        for txt, icon in [
            ("Sintáctico", "🔎"),
            ("Semántico", "🔬"),
            ("Código Intermedio", "🛠"),
            ("Optimización", "⚡"),
            ("Código Objeto", "🗃"),
        ]:
            tk.Button(
            self.analisis_frame, text=f"{icon} {txt}", width=20,
            font=("Segoe UI", 11, "bold"), bg="#dadada", fg="#888",
            state=tk.DISABLED, relief="flat", bd=0, padx=8, pady=4
        ).pack(side=tk.LEFT, padx=10, pady=2)        
        error_panel = tk.Frame(root, bg="#fff9db", height=200, bd=2, relief="groove")
        error_panel.pack(fill="x", padx=18, pady=(2, 8))
        error_panel.pack_propagate(False)
        self.error_box = tk.Label(
            error_panel, text="", bg="#fff9db", fg="#d47615",
            font=("Segoe UI", 12, "bold"), anchor="w", justify="left", padx=12, pady=16
        )
        self.error_box.pack(fill="both", padx=8, pady=6, expand=True)

        self._update_line_numbers()

    def _on_mousewheel(self, event):
        if event.num == 5 or event.delta == -120:
            self.text_area.yview_scroll(1, "unit")
            self.line_numbers.yview_scroll(1, "unit")
        elif event.num == 4 or event.delta == 120:
            self.text_area.yview_scroll(-1, "unit")
            self.line_numbers.yview_scroll(-1, "unit")
        return "break"  # Evita doble scroll


    def cargar_archivo(self):
        archivo = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if archivo:
            with open(archivo, "r", encoding="utf-8") as f:
                contenido = f.read()
                self.text_area.delete("1.0", tk.END)
                self.text_area.insert(tk.END, contenido)
            self._update_line_numbers()

    def limpiar_texto(self):
        self.text_area.delete("1.0", tk.END)
        self.error_box.config(text="")
        self._update_line_numbers()
        try:
            self.ventana_tabla.destroy()
        except:
            pass

    def analizar_lexico(self):
        self.contenido = self.text_area.get("1.0", tk.END).strip()
        auxilio = AnalisisLexico()
        self.tokensTipoB, self.erroresB, self.contErrorB, self.tokens = auxilio.sacarTokens(self.contenido)
        self.mostrar_errores(self.erroresB)

        for widget in self.analisis_frame.winfo_children():
            widget.destroy()

        tk.Button(
            self.analisis_frame, text="🧐 Léxico", width=20,
            font=("Segoe UI", 11, "bold"), bg="#b2ebc5", fg="#285642",
            activebackground="#8ad9a6", activeforeground="#285642",
            command=self.analizar_lexico, padx=8, pady=4).pack(side=tk.LEFT, padx=10, pady=2)

        for txt, icon in [
            ("Sintáctico", "🔎"),
            ("Semántico", "🔬"),
            ("Código Intermedio", "🛠"),
            ("Optimización", "⚡"),
            ("Código Objeto", "🗃"),
    ]:
            tk.Button(
            self.analisis_frame, text=f"{icon} {txt}", width=20,
            font=("Segoe UI", 11, "bold"), bg="#dadada", fg="#888",
            state=tk.DISABLED, relief="flat", bd=0, padx=8, pady=4
        ).pack(side=tk.LEFT, padx=10, pady=2)

        if self.contErrorB == 0:
            
            for widget in self.analisis_frame.winfo_children():
                widget.destroy()

            tk.Button(
                self.analisis_frame, text="🧐 Léxico", width=20,
                font=("Segoe UI", 11, "bold"), bg="#b2ebc5", fg="#285642",
                activebackground="#8ad9a6", activeforeground="#285642",
                command=self.analizar_lexico, padx=8, pady=4).pack(side=tk.LEFT, padx=10, pady=2)
            
            tk.Button(
                self.analisis_frame, text="🔎 Sintáctico", width=20,
                font=("Segoe UI", 11, "bold"), bg="#c5d9eb", fg="#22459b",
                activebackground="#a6c8e3", activeforeground="#22459b",
                command=self.analizar_sintactico, padx=8, pady=4).pack(side=tk.LEFT, padx=10, pady=2)

            for txt, icon in [
            ("Semántico", "🔬"),
            ("Código Intermedio", "🛠"),
            ("Optimización", "⚡"),
            ("Código Objeto", "🗃"),
        ]:
             tk.Button(
                self.analisis_frame, text=f"{icon} {txt}", width=20,
                font=("Segoe UI", 11, "bold"), bg="#dadada", fg="#888",
                state=tk.DISABLED, relief="flat", bd=0, padx=8, pady=4
            ).pack(side=tk.LEFT, padx=10, pady=2)

            
            tabla_final = armar_tabla_con_referencia(self.tokensTipoB)
            self.mostrar_tabla_referencias(tabla_final)

        """def analizar_sintactico(self):
        import io
        import contextlib
        from tkinter.scrolledtext import ScrolledText

        self.contenido = self.text_area.get("1.0", tk.END).strip()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            sintactico = SintacticoRetroceso(self.tokensTipoB, self.tokens)
        salida = buffer.getvalue()

        ventana = tk.Toplevel(self.root)
        ventana.title("Salida Sintáctico")
        ventana.geometry("1100x750")
        texto = ScrolledText(ventana, font=("Consolas", 13), bg="#f7faff", fg="#22459b", wrap=tk.WORD)
        texto.pack(expand=True, fill="both", padx=18, pady=18)
        
        lineas = salida.strip().split('\n')
        numeradas = []
       
        if len(lineas) > 3:
            lineas_filtradas = lineas[1:-2]
        else:
            lineas_filtradas = lineas

        numeradas = []
        import re
        for idx, linea in enumerate(lineas_filtradas, 1):
           
            con_corchetes = linea
            if "&" in con_corchetes:
                partes = con_corchetes.rsplit("&", 1)
                con_corchetes = "#".join(partes)
            if con_corchetes.strip():
                numeradas.append(f"{idx:03d}: {con_corchetes}\n")
            else:
                numeradas.append("")
        texto.insert(tk.END, "\n".join(numeradas))
        texto.yview_moveto(0)
        texto.config(state=tk.DISABLED)"""

    def mostrar_errores(self, errores):
        self.error_box.config(text="\n".join(errores))

    def analizar_sintactico(self):
        import io
        import contextlib
        from tkinter.scrolledtext import ScrolledText

        self.contenido = self.text_area.get("1.0", tk.END).strip()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            sintactico = SintacticoRetroceso(self.tokensTipoB, self.tokens)
        salida = buffer.getvalue()

        ventana = tk.Toplevel(self.root)
        ventana.title("Salida Sintáctico")
        ventana.geometry("1100x750")
        texto = ScrolledText(ventana, font=("Consolas", 13), bg="#f7faff", fg="#22459b", wrap=tk.WORD)
        texto.pack(expand=True, fill="both", padx=18, pady=18)
       
        lineas = salida.strip().split('\n')
        numeradas = []
        
        if len(lineas) > 3:
            lineas_filtradas = lineas[1:-2]
        else:
            lineas_filtradas = lineas

        numeradas = []
        import re
        for idx, linea in enumerate(lineas_filtradas, 1):
           
            con_corchetes = linea
            if "&" in con_corchetes:
                partes = con_corchetes.rsplit("&", 1)
                con_corchetes = "#".join(partes)
            if con_corchetes.strip():
                numeradas.append(f"{idx:03d}: {con_corchetes}\n")
            else:
                numeradas.append("")
        texto.insert(tk.END, "\n".join(numeradas))
        texto.yview_moveto(0)
        texto.config(state=tk.DISABLED)

       
        botones = self.analisis_frame.winfo_children()
        if len(botones) >= 3:
            # Verificar si hay error en la última línea
            penultima = ""
            if len(numeradas) >= 2:
                penultima = numeradas[-2].strip()
            import re
          
            if penultima and re.search(r"\(\s*e\s*,", penultima):
                # Si hay error, mantener botón deshabilitado
                botones[2].config(
                    state=tk.DISABLED,
                    bg="#dadada", fg="#888",
                    activebackground="#dadada", activeforeground="#888"
                )
            else:
                # Habilitar botón semántico
                botones[2].config(
                    state=tk.NORMAL,
                    bg="#c5d9eb", fg="#22459b",
                    activebackground="#a6c8e3", activeforeground="#22459b",
                    command=self.analizar_semantico
                )

    def analizar_semantico(self):
        from asud import Semantico
        self.pene = Semantico(self.tokensTipoB, self.tokens, self.contenido)
        self.serrano =self.pene.analizar()

        if self.serrano:
            print("Errores semánticos encontrados.")
        else:
            print("No se encontraron errores semánticos.")
            # Activar el botón de código intermedio y optimización cuando no hay errores semánticos
            botones = self.analisis_frame.winfo_children()
            if len(botones) >= 5:  # Verificar que existen ambos botones
                # Habilitar Código Intermedio
                botones[3].config(
                    state=tk.NORMAL,
                    bg="#c5d9eb", fg="#22459b", 
                    activebackground="#a6c8e3", activeforeground="#22459b",
                    command=self.generar_codigo_intermedio
                )
                # Habilitar Optimización
                botones[4].config(
                    state=tk.NORMAL,
                    bg="#fff9c4", fg="#f57f17",
                    activebackground="#fff176", activeforeground="#f57f17",
                    command=self.ejecutar_optimizacion_ciclo
                )

    def generar_codigo_intermedio(self):
        """Función que llama a P-CODE y Notación Polaca"""
        import tkinter as tk
        from tkinter import ttk
        
        # Crear ventana principal para elegir tipo de código intermedio
        ventana_seleccion = tk.Toplevel(self.root)
        ventana_seleccion.title("Código Intermedio")
        ventana_seleccion.geometry("550x500")
        ventana_seleccion.config(bg="#f7faff")
        ventana_seleccion.transient(self.root)
        ventana_seleccion.grab_set()
        
        # Centrar la ventana
        ventana_seleccion.update_idletasks()
        x = (ventana_seleccion.winfo_screenwidth() // 2) - (550 // 2)
        y = (ventana_seleccion.winfo_screenheight() // 2) - (500 // 2)
        ventana_seleccion.geometry(f"550x500+{x}+{y}")
        
        # Frame principal
        frame_principal = tk.Frame(ventana_seleccion, bg="#f7faff", padx=30, pady=30)
        frame_principal.pack(fill="both", expand=True)
        
        # Título
        titulo = tk.Label(
            frame_principal, 
            text="Seleccione el tipo de código intermedio:",
            font=("Segoe UI", 15, "bold"),
            bg="#f7faff", fg="#22459b"
        )
        titulo.pack(pady=(0, 20))
        
        # Frame para los botones
        frame_botones = tk.Frame(frame_principal, bg="#f7faff")
        frame_botones.pack(expand=True)
        
        # Estilo para los botones
        style_btn = {
            "font": ("Segoe UI", 12, "bold"),
            "width": 20,
            "height": 1,
            "relief": "flat",
            "bd": 0,
            "cursor": "hand2"
        }
        
        # Botón P-CODE
        btn_pcode = tk.Button(
            frame_botones,
            text="📋 P-CODE",
            bg="#4CAF50", fg="white",
            activebackground="#45a049", activeforeground="white",
            command=lambda: self.ejecutar_pcode(ventana_seleccion),
            **style_btn
        )
        btn_pcode.pack(pady=5)
        
        # Botón Notación Polaca
        btn_polaca = tk.Button(
            frame_botones,
            text="🧮 Notación Polaca",
            bg="#2196F3", fg="white", 
            activebackground="#1976D2", activeforeground="white",
            command=lambda: self.ejecutar_notacion_polaca(ventana_seleccion),
            **style_btn
        )
        btn_polaca.pack(pady=5)
        
        # Botón Triplos
        btn_triplos = tk.Button(
            frame_botones,
            text="🔺 Triplos",
            bg="#9C27B0", fg="white",
            activebackground="#7B1FA2", activeforeground="white",
            command=lambda: self.ejecutar_triplos(ventana_seleccion),
            **style_btn
        )
        btn_triplos.pack(pady=5)
        
        # Botón Cuádruplos
        btn_cuadruplos = tk.Button(
            frame_botones,
            text="🔶 Cuádruplos",
            bg="#E91E63", fg="white",
            activebackground="#C2185B", activeforeground="white",
            command=lambda: self.ejecutar_cuadruplos(ventana_seleccion),
            **style_btn
        )
        btn_cuadruplos.pack(pady=5)

        # Botón Mostrar Todos
        btn_todos = tk.Button(
            frame_botones,
            text="🚀 Mostrar Todos",
            bg="#FF9800", fg="white",
            activebackground="#F57C00", activeforeground="white", 
            command=lambda: self.ejecutar_todos(ventana_seleccion),
            **style_btn
        )
        btn_todos.pack(pady=5)
        
        # Botón Cancelar
        btn_cancelar = tk.Button(
            frame_botones,
            text="❌ Cancelar",
            bg="#f44336", fg="white",
            activebackground="#d32f2f", activeforeground="white",
            command=ventana_seleccion.destroy,
            **style_btn
        )
        btn_cancelar.pack(pady=(20, 0))
    
    def ejecutar_pcode(self, ventana_padre):
        """Ejecuta solo P-CODE"""
        try:
            from p_code import Puto_codigo
            ventana_padre.destroy()
            Puto_codigo(self.contenido, self.tokens, self.tokensTipoB)
        except Exception as e:
            tk.messagebox.showerror("Error", f"Error al ejecutar P-CODE: {str(e)}")
    
    def ejecutar_notacion_polaca(self, ventana_padre):
        """Ejecuta solo Notación Polaca"""
        try:
            from notacion_polaca import Notacion_Polaca
            ventana_padre.destroy()
            Notacion_Polaca(self.contenido, self.tokens, self.tokensTipoB)
        except Exception as e:
            tk.messagebox.showerror("Error", f"Error al ejecutar Notación Polaca: {str(e)}")
    
    def ejecutar_triplos(self, ventana_padre):
        """Ejecuta solo Triplos"""
        try:
            from triplos import GeneradorTriplos
            ventana_padre.destroy()
            GeneradorTriplos(self.contenido, self.tokens, self.tokensTipoB)
        except Exception as e:
            tk.messagebox.showerror("Error", f"Error al ejecutar Triplos: {str(e)}")
    
    def ejecutar_cuadruplos(self, ventana_padre):
        """Ejecuta solo Cuádruplos"""
        try:
            from cuadruplos import GeneradorCuadruplos
            ventana_padre.destroy()
            GeneradorCuadruplos(self.contenido, self.tokens, self.tokensTipoB)
        except Exception as e:
            tk.messagebox.showerror("Error", f"Error al ejecutar Cuádruplos: {str(e)}")

    def ejecutar_todos(self, ventana_padre):
        """Ejecuta todos: P-CODE, Notación Polaca, Triplos y Cuádruplos"""
        try:
            from p_code import Puto_codigo
            from notacion_polaca import Notacion_Polaca
            from triplos import GeneradorTriplos
            from cuadruplos import GeneradorCuadruplos
            ventana_padre.destroy()
            
            # Ejecutar P-CODE
            Puto_codigo(self.contenido, self.tokens, self.tokensTipoB)
            
            # Ejecutar Notación Polaca
            Notacion_Polaca(self.contenido, self.tokens, self.tokensTipoB)
            
            # Ejecutar Triplos
            GeneradorTriplos(self.contenido, self.tokens, self.tokensTipoB)
            
            # Ejecutar Cuádruplos
            GeneradorCuadruplos(self.contenido, self.tokens, self.tokensTipoB)
        except Exception as e:
            tk.messagebox.showerror("Error", f"Error al ejecutar código intermedio: {str(e)}")

    def habilitar_boton_optimizacion(self):
        """Habilita el botón de optimización después de generar código intermedio"""
        botones = self.analisis_frame.winfo_children()
        print(f"DEBUG: Número de botones = {len(botones)}")
        # Orden: 0=Léxico, 1=Sintáctico, 2=Semántico, 3=Código Intermedio, 4=Optimización, 5=Código Objeto
        if len(botones) >= 5:  # Verificar que existe el botón de optimización (índice 4)
            print("DEBUG: Habilitando botón de optimización (índice 4)...")
            botones[4].config(
                state=tk.NORMAL,
                bg="#fff9c4", fg="#f57f17",
                activebackground="#fff176", activeforeground="#f57f17",
                command=self.ejecutar_optimizacion_ciclo
            )
            print("DEBUG: Botón de optimización habilitado")
    
    def ejecutar_optimizacion_ciclo(self):
        """Ejecuta el ciclo de optimizaciones"""
        try:
            from Optimizacion_Junto import OptimizadorJunto
            from tokens_para_optimizar import AnalisisLexico as AnalisisLexicoOpt
            
            # Usar el nuevo analizador léxico para obtener tokens mejorados (strings completos)
            lexer_opt = AnalisisLexicoOpt()
            tokens_tipo_opt, _, _, tokens_opt = lexer_opt.sacarTokens(self.contenido)
            
            # Ejecutar optimización con los tokens del nuevo lexer
            optimizador = OptimizadorJunto(self.contenido, tokens_opt, tokens_tipo_opt)
            
            # EJECUTAR EL ANÁLISIS (IMPORTANTE: Esto detona el ciclo while)
            # Pasamos mostrar_ventana=False porque la ventana la creamos aquí abajo
            codigo_optimizado = optimizador.analizar(mostrar_ventana=False)
            
            # Mostrar resultados en Grid 2x2 (Estilo Claro)
            ventana_opt = tk.Toplevel(self.root)
            ventana_opt.title("Fases de Optimización")
            ventana_opt.geometry("1300x850")
            ventana_opt.config(bg="#f0f8ff") # Fondo claro

            # Contenedor principal
            main_frame = tk.Frame(ventana_opt, bg="#f0f8ff")
            main_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            # Configurar pesos para que se expanda 2x2
            main_frame.columnconfigure(0, weight=1)
            main_frame.columnconfigure(1, weight=1)
            main_frame.rowconfigure(0, weight=1)
            main_frame.rowconfigure(1, weight=1)

            # Definir las fases y su posición en la grilla
            fases = [
                ("Eliminación de secuencias nulas", optimizador.fases_codigo["nulas"], 0, 0),
                ("Reducción de potencias", optimizador.fases_codigo["potencias"], 0, 1),
                ("Precalcular expresiones constantes", optimizador.fases_codigo["constantes"], 1, 0),
                ("Propagación de copias", optimizador.fases_codigo["copias"], 1, 1)
            ]
            
            for titulo, contenido_fase, fila, col in fases:
                # Frame para cada panel
                panel = tk.Frame(main_frame, bg="#f0f8ff", bd=1, relief="solid")
                panel.grid(row=fila, column=col, sticky="nsew", padx=5, pady=5)
                
                # Título del panel (Azul oscuro)
                lbl = tk.Label(
                    panel, text=titulo, 
                    font=("Segoe UI", 14, "bold"), bg="#f0f8ff", fg="#2c3e50"
                )
                lbl.pack(pady=(5, 5))
                
                # Área de texto (Fondo blanco, texto oscuro)
                text_area = scrolledtext.ScrolledText(
                    panel, font=("Consolas", 11), 
                    bg="#ffffff", fg="#2c3e50", 
                    insertbackground="black", relief="flat", bd=1
                )
                text_area.pack(fill="both", expand=True, padx=5, pady=5)
                
                text_area.insert("1.0", contenido_fase)
                text_area.config(state="disabled")
            
            print("\n✅ Optimización completada exitosamente")
            
        except Exception as e:
            import traceback
            error_msg = f"Error al ejecutar optimización: {str(e)}\n{traceback.format_exc()}"
            print(error_msg)
            tk.messagebox.showerror("Error", f"Error al ejecutar optimización: {str(e)}")

    def mostrar_tabla_referencias(self, tabla_final):
        self.ventana_tabla = tk.Toplevel(self.root)
        self.ventana_tabla.title("Tabla de Tokens")
        self.ventana_tabla.geometry("770x420")
        self.ventana_tabla.config(bg="#f7faff")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="#f7faff",
                        foreground="#22459b",
                        rowheight=28,
                        fieldbackground="#f7faff",
                        font=("Segoe UI", 11))
        style.map("Treeview", background=[('selected', '#b3bde6')])
        style.configure("Treeview.Heading",
                        background="#22459b",
                        foreground="white",
                        font=("Segoe UI", 12, "bold"))

        tree = ttk.Treeview(self.ventana_tabla, columns=("Token", "Tipo", "Declara", "Referencia"), show="headings", selectmode="browse")
        tree.heading("Token", text="Token")
        tree.heading("Tipo", text="Tipo")
        tree.heading("Declara", text="Declara")
        tree.heading("Referencia", text="Referencia")
        tree.column("Token", width=120, anchor="center")
        tree.column("Tipo", width=160, anchor="center")
        tree.column("Declara", width=80, anchor="center")
        tree.column("Referencia", width=260, anchor="center")

        for i, row in enumerate(tabla_final):
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            tree.insert("", tk.END, values=row, tags=(tag,))
        tree.tag_configure("evenrow", background="#f7faff")
        tree.tag_configure("oddrow", background="#e9edf5")

        tree.pack(expand=True, fill="both", pady=20, padx=10)

    def _update_line_numbers(self, event=None):
        lines = int(self.text_area.index('end-1c').split('.')[0])
        line_numbers_string = "\n".join(str(i) for i in range(1, lines))
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)
        self.line_numbers.insert("1.0", line_numbers_string)
        self.line_numbers.config(state=tk.DISABLED)

    def _on_scroll(self, *args):
        self.text_area.yview(*args)
        first, last = self.text_area.yview()
        self.line_numbers.yview_moveto(first)

root = tk.Tk()
app = CompiladorGUI(root)
root.mainloop()
 