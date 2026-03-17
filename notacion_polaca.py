class Notacion_Polaca:
    def __init__ (self, contenido, tokens, tokens_tipo):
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
        self.variables_asignacion = []  # Lista para almacenar las variables de cada operación
        self.analizar()

    def analizar (self):
        self.sacar_variables()
        self.ver_oper_arit()
        
        for i, operacion in enumerate(self.oper_arit):
            if operacion:  
                if "=" in operacion:
                    idx_igual = operacion.index("=")
                    variable = operacion[0]  # La variable está al inicio de la operación
                    self.variables_asignacion.append(variable)
                    expresion_derecha = operacion[idx_igual + 1:]
                else:
                    self.variables_asignacion.append("")  # Sin variable de asignación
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
        
        # Paso inicial - mostrar la expresión original
        pasos.append({
            'paso': 'Inicio',
            'caracter': f"{''.join(expresion)}",
            'operandos': [],
            'operadores': [],
            'salida': []
        })
        
        while k < len(expresion):
            if k >= len(expresion):
                break
            
            token_actual = expresion[k]  # Ahora trabajamos con tokens completos
            
            if token_actual in self.operadores_ingresa:
                pila_operadores.append(token_actual)
                # Guardar paso después de agregar operador
                pasos.append({
                    'paso': f'Paso {len(pasos)}',
                    'caracter': f"{token_actual}",
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
                k += 1
                self.k += 1
                j += 1
                
            elif token_actual not in self.operadores_ingresa and token_actual not in operador_saca:
                pila_operandos.append(token_actual)  # Ahora guarda el token completo (ej: "n1", "123")
                # Guardar paso después de agregar operando
                pasos.append({
                    'paso': f'Paso {len(pasos)}',
                    'caracter': f"{token_actual}",
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
                k += 1
                self.k += 1
                i += 1
                
            elif token_actual in operador_saca:
                pila_operadores.append(token_actual)
                # Guardar estado antes de procesar el paréntesis de cierre
                pasos.append({
                    'paso': f'Paso {len(pasos)}',
                    'caracter': f"{token_actual}",
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
                
                pila_operadores, pila_operandos, i, j = self.agregar_a_salida(pila_operandos, pila_operadores, i, j)
                
                # Guardar estado después de procesar
                pasos.append({
                    'paso': f'Paso {len(pasos)}',
                    'caracter': "Resolver",
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
                k += 1
                self.k += 1
                j += 1
        
        # Vaciar pilas restantes
        while pila_operandos:
            token = pila_operandos.pop(0)
            self.salida.append(token)
            pasos.append({
                'paso': f'Paso {len(pasos)}',
                'caracter': f"{token}",
                'operandos': pila_operandos.copy(),
                'operadores': pila_operadores.copy(),
                'salida': self.salida.copy()
            })
            
        while pila_operadores:
            if pila_operadores[-1] not in ["(", ")"]:
                token = pila_operadores.pop()
                self.salida.append(token)
                pasos.append({
                    'paso': f'Paso {len(pasos)}',
                    'caracter': f"{token}",
                    'operandos': pila_operandos.copy(),
                    'operadores': pila_operadores.copy(),
                    'salida': self.salida.copy()
                })
            else:
                pila_operadores.pop()
        
        # Agregar paso final con el resultado
        pasos.append({
            'paso': 'Final',
            'caracter': f"{' '.join(self.salida)}",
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
                
                # Agregar a la salida en el orden correcto (mantiene tokens completos)
                self.salida.append(segundo_operando)
                self.salida.append(primer_operando)
                
                # Agregar los operadores procesados
                for op in reversed(operadores_temp):
                    self.salida.append(op)
                
                # Reemplazar los dos operandos procesados con una variable temporal
                # para mantener la estructura de las pilas
                operandos.append('varTemp')
                i -= 1  # Solo decrementamos en 1 porque reemplazamos 2 por 1
                
            elif len(operandos) >= 1:
                operando = operandos.pop()
                self.salida.append(operando)
                
                # Agregar los operadores procesados
                for op in reversed(operadores_temp):
                    self.salida.append(op)
                
                # Reemplazar el operando procesado con variable temporal
                operandos.append('varTemp')
                # i se mantiene igual porque reemplazamos 1 por 1
            
            j -= 1 
        
        return operadores, operandos, i, j

    def quitar_espacios(self, expresion):
        if isinstance(expresion, str):
            # Tokenizar correctamente manteniendo números decimales, variables y operadores
            import re
            # Patrón actualizado para incluir números decimales (ej: 8.5, 10.25)
            tokens = re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*|\d+\.\d+|\d+|[+\-*/()]', expresion.replace(" ", ""))
            return tokens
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

        root = tk.Toplevel()
        root.title("Notación Polaca - Pasos Detallados")
        root.geometry("1600x900+50+50")
        root.configure(bg="#f7f9fc")

        style = ttk.Style(root)
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('Treeview', font=('Consolas', 11), rowheight=30, background='#ffffff', fieldbackground='#ffffff')
        style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'), background='#e6eef8')
        style.map('Treeview', background=[('selected', '#cde7ff')])

        container = ttk.Frame(root, padding=(15,15))
        container.pack(fill='both', expand=True)

        canvas = tk.Canvas(container, bg='#f7f9fc', highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0,0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        for idx, (expresion, pasos) in enumerate(zip(self.operaciones_con_parentesis, self.pasos_operaciones)):
            # Frame principal de la operación
            frame_op = ttk.LabelFrame(scrollable_frame, text=f"Operación {idx + 1}: {expresion}", padding=(10,10))
            frame_op.pack(pady=15, padx=10, fill='both', expand=True)

            # Crear treeview con columnas mejoradas
            cols = ("Pila Operandos", "Pila Operadores", "Salida")
            tree = ttk.Treeview(frame_op, columns=cols, show='headings', selectmode='browse')

            # Configurar encabezados
            tree.heading('Pila Operandos', text='Pila Operandos')
            tree.heading('Pila Operadores', text='Pila Operadores')
            tree.heading('Salida', text='Salida (Notación Polaca)')

            # Configurar anchos de columna
            tree.column('Pila Operandos', width=400, anchor='w')
            tree.column('Pila Operadores', width=400, anchor='w')
            tree.column('Salida', width=600, anchor='w')

            # Configurar estilos de filas
            tree.tag_configure('inicio', background='#e8f5e8', foreground='#2d5016')
            tree.tag_configure('final', background='#fff2cc', foreground='#7c6b00')
            tree.tag_configure('operando', background='#e1f5fe', foreground='#01579b')
            tree.tag_configure('operador', background='#fce4ec', foreground='#880e4f')
            tree.tag_configure('proceso', background='#f3e5f5', foreground='#4a148c')
            tree.tag_configure('vaciar', background='#fff8e1', foreground='#e65100')

            # Insertar pasos en el treeview
            for ridx, paso in enumerate(pasos):
                paso_num = paso.get('paso', f'Paso {ridx + 1}')
                accion = paso.get('caracter', '')
                
                # Formatear las pilas y salida para mejor visualización
                # Aplicar limpieza de varTemp antes de formatear
                operandos_originales = paso.get('operandos', [])
                operadores_originales = paso.get('operadores', [])
                
                operandos_str = self.formatear_pila(operandos_originales)
                operadores_str = self.formatear_pila(operadores_originales)
                salida_str = self.formatear_salida(paso.get('salida', []))
                
                # Determinar el tag según el tipo de paso
                if 'Inicio' in str(paso_num):
                    tag = 'inicio'
                elif 'Final' in str(paso_num):
                    tag = 'final'
                elif accion == 'Resolver':
                    tag = 'proceso'
                elif accion in ['+', '-', '*', '/', '(', ')']:
                    if accion in ['+', '-', '*', '/']:
                        tag = 'operador'
                    elif accion == ')':
                        tag = 'proceso'
                    else:
                        tag = 'operador'
                elif accion.isalnum():  # números o variables
                    tag = 'operando'
                else:
                    tag = 'even' if ridx % 2 == 0 else 'odd'
                
                tree.insert('', 'end', values=(operandos_str, operadores_str, salida_str), tags=(tag,))

            tree.pack(pady=(10,15), padx=5, fill='both', expand=True)

            # Mostrar resultado final destacado
            if self.resultados_polaca and idx < len(self.resultados_polaca):
                # Limpiar varTemp del resultado final también
                resultado_limpio = self.limpiar_var_temp(self.resultados_polaca[idx])
                resultado_filtrado = [x for x in resultado_limpio if x != '']
                resultado_str = ' '.join(resultado_filtrado)
                
                # Agregar la variable de asignación al final si existe
                if idx < len(self.variables_asignacion) and self.variables_asignacion[idx]:
                    resultado_completo = f"{resultado_str} {self.variables_asignacion[idx]} ="
                else:
                    resultado_completo = resultado_str
                
                resultado_frame = tk.Frame(frame_op, bg='#d4edda', relief='solid', bd=2)
                resultado_frame.pack(fill='x', padx=5, pady=(0,10))
                
                # Título del resultado
                titulo_lbl = tk.Label(resultado_frame, text='🎯 RESULTADO FINAL:', 
                                    font=('Segoe UI', 12, 'bold'), 
                                    bg='#d4edda', fg='#155724')
                titulo_lbl.pack(pady=(8,2))
                
                # Resultado
                resultado_lbl = tk.Label(resultado_frame, text=resultado_completo, 
                                       font=('Consolas', 14, 'bold'), 
                                       bg='#d4edda', fg='#155724')
                resultado_lbl.pack(pady=(2,8))

        # Botón para cerrar
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=20)
        btn_cerrar = tk.Button(btn_frame, text='Cerrar Ventana', command=root.destroy, 
                              font=('Segoe UI', 12, 'bold'), bg='#dc3545', fg='white', 
                              padx=20, pady=8, bd=0, cursor='hand2')
        btn_cerrar.pack()

        root.mainloop()

    def limpiar_var_temp(self, lista):
        """Reemplaza 'varTemp' por cadena vacía pero mantiene todo lo demás"""
        if not lista:
            return []
        return ['' if x == 'varTemp' else x for x in lista]
    
    def formatear_pila(self, pila):
        """Formatea una pila para mostrarla de manera más clara"""
        if not pila:
            return "[ ]"
        # Limpiar variables temporales y luego filtrar cadenas vacías
        pila_limpia = self.limpiar_var_temp(pila)
        pila_filtrada = [x for x in pila_limpia if x != '']
        if not pila_filtrada:
            return "[ ]"
        return f"[ {' , '.join(str(x) for x in pila_filtrada)} ]"
    
    def formatear_salida(self, salida):
        """Formatea la salida para mostrarla de manera más clara"""
        if not salida:
            return "[ ]"
        # Limpiar varTemp de la salida también
        salida_limpia = self.limpiar_var_temp(salida)
        salida_filtrada = [x for x in salida_limpia if x != '']
        return f"[ {' '.join(str(x) for x in salida_filtrada)} ]"

