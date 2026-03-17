import re

class GeneradorCuadruplos:
    def __init__(self, contenido=None, tokens=None, tokens_tipo=None):
        self.contenido = contenido
        self.tokens = tokens
        self.tokens_tipo = tokens_tipo
        self.cuadruplos = []
        self.cuadruplos_grupos = []  # Lista de listas para múltiples expresiones
        self.variables = {}
        self.auxiliar_actual = 1
        self.operadores = ["*", "/", "+", "-", "="]
        self.oper_arit = []
        self.resultados_por_expresion = []
        
        # Si se proporcionan tokens, analizar automáticamente
        if self.tokens and self.tokens_tipo:
            self.analizar()
    
    def analizar(self):
        """Analiza los tokens para extraer operaciones aritméticas"""
        self.sacar_variables()
        self.ver_oper_arit()
        
        # Generar cuádruplos para cada operación aritmética
        for i, operacion in enumerate(self.oper_arit):
            if operacion:
                # Buscar el signo igual
                if "=" in operacion:
                    idx_igual = operacion.index("=")
                    variable = operacion[idx_igual - 1]
                    expresion_derecha = operacion[idx_igual + 1:]
                    
                    # Reiniciar cuádruplos para cada operación
                    self.cuadruplos = []
                    self.auxiliar_actual = 1
                    
                    # Procesar la expresión
                    if expresion_derecha:
                        self.procesar_expresion_desde_tokens(expresion_derecha, variable)
                        # Guardar los cuádruplos de esta operación
                        self.cuadruplos_grupos.append(list(self.cuadruplos))
        
        # Mostrar la ventana con los cuádruplos
        self.mostrar_cuadruplos_ventana()
    
    def sacar_variables(self):
        """Extrae las variables de los tokens_tipo"""
        self.variablesss = []
        for token_info in self.tokens_tipo:
            token, tipo, linea = token_info
            if tipo == "Identificador":
                self.variablesss.append(token)
    
    def ver_oper_arit(self):
        """Extrae operaciones aritméticas de los tokens"""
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
                    if i_puntoComa >= len(self.tokens) or self.tokens[i_puntoComa] == ";":
                        bandpunntocoma = False
                self.oper_arit.append(auxiliar)
                auxiliar = []
                i_puntoComa = 0
            i += 1
    
    def procesar_expresion_desde_tokens(self, tokens_expresion, variable=None):
        """Procesa una expresión desde tokens y genera cuádruplos"""
        self.auxiliar_actual = 1
        
        # Procesar la expresión
        resultado_final = self.generar_cuadruplos_simple(tokens_expresion)
        
        # Si hay variable, agregar cuádruple de asignación
        if variable:
            self.cuadruplos.append({
                'operando': '=',
                'oper1': resultado_final,
                'oper2': '',
                'auxilio': variable
            })
        
        return resultado_final

    # ====== NUEVO: soporte multi-expresión ======
    def dividir_expresiones(self, texto: str):
        """Divide un texto en expresiones usando salto de línea o punto y coma."""
        partes = re.split(r'[;\n]+', texto)
        return [p.strip() for p in partes if p.strip()]
    
    def procesar_varias_expresiones(self, texto: str):
        """Procesa múltiples expresiones y agrupa los cuádruplos por expresión.
        Reinicia V1 en cada expresión.
        """
        self.cuadruplos_grupos = []
        self.resultados_por_expresion = []
        expresiones = self.dividir_expresiones(texto)
        ultimo = None
        for expr in expresiones:
            self.cuadruplos = []
            self.auxiliar_actual = 1
            ultimo = self.procesar_expresion(expr)
            self.cuadruplos_grupos.append(list(self.cuadruplos))
            self.resultados_por_expresion.append(ultimo)
        return self.resultados_por_expresion
        
    def tokenizar(self, expresion):
        """Tokeniza la expresión en números, operadores y variables"""
        patron = r'\d+\.?\d*|[+\-/^()=]|[a-zA-Z][a-zA-Z0-9]'
        tokens = re.findall(patron, expresion)
        return [token for token in tokens if token.strip()]
    
    def procesar_expresion(self, expresion):
        """Procesa expresión y genera cuádruplos"""
        self.cuadruplos = []
        self.auxiliar_actual = 1
        tokens = self.tokenizar(expresion)
        
        if '=' in tokens:
            return self.asignacion_con_cuadruplos(tokens)
        else:
            return self.generar_cuadruplos_simple(tokens)
    
    def asignacion_con_cuadruplos(self, tokens):
        """Procesa asignación con cuádruplos"""
        indice_igual = tokens.index('=')
        nombre_variable = tokens[0]
        expresion_tokens = tokens[indice_igual + 1:]
        
        resultado_final = self.generar_cuadruplos_simple(expresion_tokens)
        
        # Agregar cuádruple de asignación
        self.cuadruplos.append({
            'operando': '=',
            'oper1': resultado_final,
            'oper2': '',
            'auxilio': nombre_variable
        })
        
        # Calcular resultado real
        resultado = self.evaluar_expresion_simple(expresion_tokens)
        self.agregar_variable(nombre_variable, resultado)
        
        return resultado
    
    def generar_cuadruplos_simple(self, tokens):
        """Genera cuádruplos respetando precedencia: ^ > */ > +-"""
        if len(tokens) == 1:
            return str(tokens[0])
        
        # Procesar exponentes primero (^)
        tokens = self.procesar_operadores(tokens, ['^'])
        
        # Procesar multiplicación y división (*, /)
        tokens = self.procesar_operadores(tokens, ['*', '/'])
        
        # Procesar suma y resta (+, -)
        tokens = self.procesar_operadores(tokens, ['+', '-'])
        
        return str(tokens[0]) if tokens else "V1"
    
    def procesar_operadores(self, tokens, operadores):
        """Procesa operadores específicos de izquierda a derecha"""
        i = 1
        while i < len(tokens) - 1:
            if tokens[i] in operadores:
                # Crear cuádruple
                oper1 = str(tokens[i-1])
                operador = tokens[i]
                oper2 = str(tokens[i+1])
                auxilio = f"V{self.auxiliar_actual}"
                self.auxiliar_actual += 1
                
                self.cuadruplos.append({
                    'operando': operador,
                    'oper1': oper1,
                    'oper2': oper2,
                    'auxilio': auxilio
                })
                
                # Reemplazar la operación con su auxiliar
                tokens = tokens[:i-1] + [auxilio] + tokens[i+2:]
                i = 1  # Reiniciar desde el principio
            else:
                i += 1
        
        return tokens
    
    def evaluar_expresion_simple(self, tokens):
        """Evalúa expresión para obtener resultado numérico"""
        try:
            expresion_str = ' '.join(str(t) for t in tokens)
            
            # Reemplazar variables
            for var, val in self.variables.items():
                expresion_str = expresion_str.replace(var, str(val))
            
            # Reemplazar ^ por **
            expresion_str = expresion_str.replace('^', '')
            
            return eval(expresion_str)
        except:
            return 0
    
    def agregar_variable(self, nombre, valor):
        """Agrega variable al diccionario"""
        self.variables[nombre] = valor
    
    def limpiar(self):
        """Limpia cuádruplos y reinicia contador"""
        self.cuadruplos = []
        self.auxiliar_actual = 1
        self.cuadruplos_grupos = []
        self.resultados_por_expresion = []

    def mostrar_cuadruplos_ventana(self):
        """Muestra una ventana con los cuádruplos generados"""
        import tkinter as tk
        from tkinter import ttk

        # Ventana principal
        root = tk.Toplevel()
        root.title("CUÁDRUPLOS")
        root.geometry("900x600")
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

        # Canvas con scrollbar para múltiples operaciones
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

        # Mostrar cuádruplos para cada operación
        for idx, (operacion, cuadruplos_operacion) in enumerate(zip(self.oper_arit, self.cuadruplos_grupos)):
            if operacion and "=" in operacion:
                # Frame para cada operación
                frame_op = ttk.LabelFrame(scrollable_frame, text=f"Operación {idx + 1}: {' '.join(operacion)}")
                frame_op.pack(pady=10, padx=6, fill='both', expand=True)

                # Treeview para mostrar los cuádruplos (sin columna índice)
                cols = ("Operando", "Operador 1", "Operador 2", "Auxiliar")
                tree = ttk.Treeview(frame_op, columns=cols, show='headings', selectmode='browse')

                # Configurar columnas y encabezados
                tree.heading('Operando', text='Operando')
                tree.heading('Operador 1', text='Operador 1')
                tree.heading('Operador 2', text='Operador 2')
                tree.heading('Auxiliar', text='Auxiliar')

                tree.column('Operando', width=140, anchor='center')
                tree.column('Operador 1', width=140, anchor='center')
                tree.column('Operador 2', width=140, anchor='center')
                tree.column('Auxiliar', width=140, anchor='center')

                # Aplicar colores similares a notación polaca
                tree.tag_configure('suma', background='#e8f5e8', foreground='#2d5016')  # Verde para suma
                tree.tag_configure('resta', background='#e1f5fe', foreground='#01579b')  # Azul para resta
                tree.tag_configure('multiplicacion', background='#fce4ec', foreground='#880e4f')  # Rosa para multiplicación
                tree.tag_configure('division', background='#fff2cc', foreground='#7c6b00')  # Amarillo para división
                tree.tag_configure('asignacion', background='#f3e5f5', foreground='#4a148c')  # Morado para asignación
                tree.tag_configure('default', background='#fff8e1', foreground='#e65100')  # Naranja para otros

                # Agregar los cuádruplos de esta operación específica (sin columna índice)
                for i, cuadruplo in enumerate(cuadruplos_operacion):
                    # Asignar colores basados en el operando
                    operando = cuadruplo['operando']
                    if operando == '+':
                        tag = 'suma'
                    elif operando == '-':
                        tag = 'resta'
                    elif operando == '*':
                        tag = 'multiplicacion'
                    elif operando == '/':
                        tag = 'division'
                    elif operando == '=':
                        tag = 'asignacion'
                    else:
                        tag = 'default'
                    
                    tree.insert('', 'end', values=(
                        cuadruplo['operando'],
                        cuadruplo['oper1'],
                        cuadruplo['oper2'],
                        cuadruplo['auxilio']
                    ), tags=(tag,))

                # Empaquetar la tabla
                tree.pack(pady=(6,8), padx=6, fill='both', expand=True)

        # Botón para cerrar
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=14)
        btn_cerrar = tk.Button(btn_frame, text='Cerrar', command=root.destroy, font=('Segoe UI', 11, 'bold'), bg='#ff6b6b', fg='white', padx=10, pady=6, bd=0)
        btn_cerrar.pack()

        root.mainloop()