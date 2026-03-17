class Notacion_Polaca:
    def _init_ (self, contenido, tokens, tokens_tipo):
        self.contenido = contenido
        self.tokens = tokens
        self.tokens_tipo = tokens_tipo
        self.jerarquia = [(1, ["*","/"]), (2, ["+","-"])]
        self.operadores = ["*","/","+","-"]
        # mas de la mitad no se usan pero no se cuales asi que no borras porque ya no jalaria, tal vez
        self.pila_operadores = []
        self.pila_operandos = []
        self.salida = []
        self.indice = 0
        self.operaciones_sin_parentesis = []
        self.operaciones_con_parentesis = []
        self.resultados_polaca = []
        self.pasos_operaciones = []
        self.valores_variables = []
        self.variable_numerica = []
        self.analizar()

    def analizar (self):
        self.sacar_variables()
        self.ver_oper_arit()
        
        for i, operacion in enumerate(self.oper_arit):
            if operacion:  
                if "=" in operacion:
                    idx_igual = operacion.index("=")
                    expresion_derecha = operacion[idx_igual + 1:]
                else:
                    expresion_derecha = operacion
                
                if expresion_derecha: 
                    resultado = self.poner_parentesis(expresion_derecha)
                    self.operaciones_con_parentesis.append(resultado)
        
        for oper in self.operaciones_con_parentesis:
            resultado_polaca, pasos = self.notacion_polaca(oper)
            self.resultados_polaca.append(resultado_polaca)
            self.pasos_operaciones.append(pasos)
        
        # Mostrar la ventana con las tablas
        self.mostrar_pasos_ventana_all()

    def notacion_polaca(self, expresion):
        pila_operandos = []
        pila_operadores = []
        i = 0
        j = 0
        k = 0
        self.k = 0
        self.operadores_ingresa = ["+", "-", "*", "/", "("]
        operador_saca = [")"]
        expresion = self.quitar_espacios(expresion)
        pasos = []  # Lista para almacenar los pasos
        
        print(f"\nProcesando expresión: {''.join(expresion)}")
        while k < len(expresion):
            if k >= len(expresion):
                break
                
            if expresion[k] in self.operadores_ingresa:
                pila_operadores.append(expresion[k])
                k += 1
                self.k += 1
                j += 1
            elif expresion[k] not in self.operadores_ingresa and expresion[k] not in operador_saca:
                pila_operandos.append(expresion[k])
                k += 1
                self.k += 1
                i += 1
            elif expresion[k] in operador_saca:
                pila_operadores.append(expresion[k])
                k += 1
                self.k += 1
                j += 1
                # Guardar estado antes de procesar
                pasos.append({
                    'paso': len(pasos) + 1,
                    'caracter': expresion[k-1],
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
                pila_operadores, pila_operandos, i, j = self.agregar_a_salida(pila_operandos, pila_operadores, i, j)
                # Guardar estado después de procesar
                pasos.append({
                    'paso': len(pasos) + 1,
                    'caracter': 'procesado',
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
        
        while pila_operandos:
            self.salida.append(pila_operandos.pop(0))
        while pila_operadores:
            if pila_operadores[-1] not in ["(", ")"]:
                self.salida.append(pila_operadores.pop())
            else:
                pila_operadores.pop()
        
        # Agregar paso final
        pasos.append({
            'paso': len(pasos) + 1,
            'caracter': 'final',
            'operandos': [],
            'operadores': [],
            'salida': self.salida.copy()
        })
        
        print(f"Notación polaca final: {self.salida}")
        print("------")
        temp_salida = self.salida.copy()
        self.salida = [] 
        return temp_salida, pasos

    def agregar_a_salida(self, operandos, operadores, i, j):
        """Sacar los ultimos dos elementos de operandos, los parentesis y el operador correspondiente de operadores y agregarlos a la salida en notacion polaca"""
        
        if len(operadores) >= 1 and operadores[-1] == ")":
            operadores.pop()  # Quitar el ")"
            
            operadores_temp = []
            while operadores and operadores[-1] != "(":
                operadores_temp.append(operadores.pop())
                j -= 1
            
            if operadores and operadores[-1] == "(":
                operadores.pop()
                j -= 1
            
            if len(operandos) >= 2:
                segundo_operando = operandos.pop()
                primer_operando = operandos.pop()
                self.salida.append(primer_operando)
                self.salida.append(segundo_operando)
                i -= 2
            elif len(operandos) >= 1:
                self.salida.append(operandos.pop())
                i -= 1
            
            for op in reversed(operadores_temp):
                self.salida.append(op)
            
            j -= 1 
        
        return operadores, operandos, i, j

    def quitar_espacios(self, expresion):
        if isinstance(expresion, str):
            return list(expresion.replace(" ", ""))
        elif isinstance(expresion, list):
            return [token for token in expresion if token.strip() != '']
        return expresion

    def poner_parentesis(self, expresion):
        if isinstance(expresion, str):
            tokens_expr = expresion.replace(" ", "").replace("+", " + ").replace("-", " - ").replace("*", " * ").replace("/", " / ")
            tokens_expr = [t for t in tokens_expr.split() if t]
        else:
            tokens_expr = expresion
        
        postfija = self.infija_a_postfija(tokens_expr)
        parentetizada = self.postfija_a_parentetizada(postfija)
        
        return parentetizada
    
    def obtener_precedencia(self, operador):
        for prec, ops in self.jerarquia:
            if operador in ops:
                return prec
        return 0
    
    def es_operador(self, caracter):
        return caracter in self.operadores
    
    def infija_a_postfija(self, tokens):
        salida = []
        pila_operadores = []
        
        for token in tokens:
            if self.es_operador(token):
                while (pila_operadores and 
                       pila_operadores[-1] != '(' and
                       self.obtener_precedencia(pila_operadores[-1]) <= self.obtener_precedencia(token)):
                    salida.append(pila_operadores.pop())
                pila_operadores.append(token)
            elif token == '(':
                pila_operadores.append(token)
            elif token == ')':
                while pila_operadores and pila_operadores[-1] != '(':
                    salida.append(pila_operadores.pop())
                if pila_operadores:
                    pila_operadores.pop() 
            else:
                salida.append(token)
        
        while pila_operadores:
            salida.append(pila_operadores.pop())
        
        return salida
    
    def postfija_a_parentetizada(self, postfija):
        pila = []
        
        for token in postfija:
            if self.es_operador(token):
                if len(pila) >= 2:
                    operando2 = pila.pop()
                    operando1 = pila.pop()
                    nueva_expr = f"({operando1} {token} {operando2})"
                    pila.append(nueva_expr)
            else:
                pila.append(token)
        
        return pila[0] if pila else ""

    def ver_oper_arit(self):
        self.oper_arit = []
        operadores = ["+", "-", "*", "/"]
        auxiliar = []
        i_puntoComa = 0
        i = 0
        bandpunntocoma = False
        while i < len(self.tokens):
            if self.tokens[i] == ";" or self.tokens[i] == "INICIA":
                i_puntoComa = i
                bandpunntocoma = True
            if bandpunntocoma == True and self.tokens[i] in operadores:
                i_puntoComa += 1
                while bandpunntocoma == True:
                    auxiliar.append(self.tokens[i_puntoComa])
                    i_puntoComa += 1
                    if self.tokens[i_puntoComa] == ";":
                        bandpunntocoma = False
                self.oper_arit.append(auxiliar)
                auxiliar = []
                i_puntoComa = 0
            i += 1

    def sacar_variables (self):
        self.variablesss = []
        for a in self.tokens_tipo:
            a1, a2, a3 = a 
            if a2 == "Identificador":
                self.variablesss.append(a1)

    def mostrar_pasos_ventana_all(self):
        """Muestra una ventana con tablas para cada operación procesada"""
        import tkinter as tk
        from tkinter import ttk

        # Ventana principal
        root = tk.Tk()
        root.title("Notación Polaca - Tablas de Operaciones")
        root.geometry("1100x780")
        root.configure(bg="#f7f9fc")

        # Estilos
        style = ttk.Style(root)
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('Treeview', font=('Consolas', 10), rowheight=26, background='#ffffff', fieldbackground='#ffffff')
        style.configure('Treeview.Heading', font=('Segoe UI', 10, 'bold'), background='#e6eef8')
        style.map('Treeview', background=[('selected', '#cde7ff')])

        # Canvas con scrollbar para múltiples tablas
        container = ttk.Frame(root, padding=(10,10))
        container.pack(fill='both', expand=True)

        canvas = tk.Canvas(container, bg='#f7f9fc', highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0,0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Título principal
        titulo = ttk.Label(scrollable_frame, text='Notación Polaca', font=('Segoe UI', 16, 'bold'), background='#f7f9fc')
        titulo.pack(pady=(6,12))

        # Mostrar cada operación con su tabla
        for idx, (expresion, pasos) in enumerate(zip(self.operaciones_con_parentesis, self.pasos_operaciones)):
            # Frame para cada operación con fondo claro
            frame_op = ttk.LabelFrame(scrollable_frame, text=f"Operación {idx + 1}: {expresion}")
            frame_op.pack(pady=10, padx=6, fill='x')

            # Treeview sin columna 'Caracter'
            cols = ("Paso", "Operandos", "Operadores", "Salida")
            tree = ttk.Treeview(frame_op, columns=cols, show='headings', selectmode='browse')

            # Configurar columnas y encabezados
            tree.heading('Paso', text='Paso')
            tree.heading('Operandos', text='Pila operandos')
            tree.heading('Operadores', text='Pila operadores')
            tree.heading('Salida', text='Salida')

            tree.column('Paso', width=60, anchor='center')
            tree.column('Operandos', width=280, anchor='w')
            tree.column('Operadores', width=280, anchor='w')
            tree.column('Salida', width=300, anchor='w')

            # Alternar colores de fila
            tree.tag_configure('odd', background='#ffffff')
            tree.tag_configure('even', background='#f3f6fb')

            # Filtrar y agregar filas con los pasos
            filtered = []
            for paso in pasos:
                # Saltar pasos 'procesado' vacíos (fila extra)
                if paso.get('caracter') == 'procesado' and not paso.get('operandos') and not paso.get('operadores') and not paso.get('salida'):
                    continue
                filtered.append(paso)

            for ridx, paso in enumerate(filtered):
                operandos_str = str(paso['operandos']) if paso['operandos'] else '[]'
                operadores_str = str(paso['operadores']) if paso['operadores'] else '[]'
                salida_str = str(paso['salida']) if paso['salida'] else '[]'
                tag = 'even' if ridx % 2 == 0 else 'odd'
                tree.insert('', 'end', values=(paso['paso'], operandos_str, operadores_str, salida_str), tags=(tag,))

            # Empaquetar la tabla y añadir padding
            tree.pack(pady=(6,8), padx=6, fill='x')

            # Mostrar resultado final con estilo
            if self.resultados_polaca and idx < len(self.resultados_polaca):
                resultado_str = ' '.join(self.resultados_polaca[idx])
                resultado_frame = ttk.Frame(frame_op)
                resultado_frame.pack(fill='x', padx=6, pady=(4,8))
                lbl = ttk.Label(resultado_frame, text=f'Resultado Final: {resultado_str}', font=('Segoe UI', 10, 'bold'))
                lbl.pack(side='left')

        # Botón para cerrar con estilo
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=14)
        btn_cerrar = tk.Button(btn_frame, text='Cerrar', command=root.quit, font=('Segoe UI', 11, 'bold'), bg='#ff6b6b', fg='white', padx=10, pady=6, bd=0)
        btn_cerrar.pack()

        root.mainloop()



# Ejemplo de uso de la clase Notacion_Polaca
if _name_ == "_main_":
    # Ejemplo de código fuente a analizar
    contenido_ejemplo = """INICIA
    ENTERO x, y, z;
    x = 5 + 3 * 2;
    y = x - 4 / 2;
    z = x * y + 1;
    ACABA"""

    # Ejemplo de tokens (lista de tokens como strings)
    tokens_ejemplo = [
        "INICIA", "ENTERO", "x", ",", "y", ",", "z", ";",
        "x", "=", "5", "+", "3", "*", "2", ";",
        "y", "=", "x", "-", "4", "/", "2", ";",
        "z", "=", "x", "*", "y", "+", "1", ";",
        "ACABA"
    ]

    # Ejemplo de tokens_tipo (lista de tuplas con token, tipo y línea)
    tokens_tipo_ejemplo = [
        ("INICIA", "Palabra Reservada", 1),
        ("ENTERO", "Palabra Reservada", 2),
        ("x", "Identificador", 2),
        (",", "Carácter", 2),
        ("y", "Identificador", 2),
        (",", "Carácter", 2),
        ("z", "Identificador", 2),
        (";", "Carácter", 2),
        ("x", "Identificador", 3),
        ("=", "Operador", 3),
        ("5", "Entero", 3),
        ("+", "Operador", 3),
        ("3", "Entero", 3),
        ("*", "Operador", 3),
        ("2", "Entero", 3),
        (";", "Carácter", 3),
        ("y", "Identificador", 4),
        ("=", "Operador", 4),
        ("x", "Identificador", 4),
        ("-", "Operador", 4),
        ("4", "Entero", 4),
        ("/", "Operador", 4),
        ("2", "Entero", 4),
        (";", "Carácter", 4),
        ("z", "Identificador", 5),
        ("=", "Operador", 5),
        ("x", "Identificador", 5),
        ("*", "Operador", 5),
        ("y", "Identificador", 5),
        ("+", "Operador", 5),
        ("1", "Entero", 5),
        (";", "Carácter", 5),
        ("ACABA", "Palabra Reservada", 6)
    ]

    # Crear una instancia de la clase Notacion_Polaca
    print("\n=== INICIANDO ANÁLISIS ===")
    analizador = Notacion_Polaca(contenido_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)