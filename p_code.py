class Puto_codigo:
    def __init__ (self, contenido, tokens, tokens_tipo):
        self.contenido = contenido
        self.tokens = tokens
        self.tokens_tipo = tokens_tipo
        self.jerarquia = [(2, ["*","/"]), (1, ["+","-"])]
        self.operadores = ["*","/","+","-"]
        # mas de la mitad no se usan pero no se cuales asi que no borras porque ya no jalaria, tal vez
        self.pila_operadores = []
        self.pila_operandos = []
        self.salida = []
        self.indice = 0
        self.operaciones_sin_parentesis = []
        self.operaciones_con_parentesis = []
        self.valores_variables = []
        self.variable_numerica = []
        self.analizar()

    def analizar (self):
        self.sacar_variables()
        self.ver_oper_arit()
        print(self.oper_arit)
        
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
        print(self.operaciones_con_parentesis)
        self.generar_pcode()
        self.mostrar_pcode_ventana()

    
    def generar_pcode(self):
        print("\n=== GENERANDO P-CODE ===")
        self.instrucciones_pcode = []  
        
        for i, operacion in enumerate(self.oper_arit):
            if operacion and "=" in operacion:
                print(f"\nOperación {i+1}: {' '.join(operacion)}")
                
                idx_igual = operacion.index("=")
                variable_destino = operacion[idx_igual - 1]
                expresion_derecha = operacion[idx_igual + 1:]
                
                instrucciones = []
                instrucciones.append(f"lda {variable_destino}")
                
                # Procesar la expresión considerando paréntesis anidados
                expresion_str = ' '.join(expresion_derecha) if isinstance(expresion_derecha, list) else expresion_derecha
                self.procesar_expresion_pcode(expresion_str, instrucciones)
                
                instrucciones.append("sto")
                
                operacion_info = {
                    'operacion': ' '.join(operacion),
                    'instrucciones': instrucciones
                }
                self.instrucciones_pcode.append(operacion_info)
                
                for instr in instrucciones:
                    print(instr)
                print()

    def procesar_expresion_pcode(self, expresion, instrucciones):
        """Procesa la expresión procesando primero los paréntesis más internos"""
        # Tokenizar la expresión
        tokens = self.tokenizar_expresion(expresion)
        print(f"Tokens: {tokens}")
        
        # Encontrar y procesar paréntesis más internos primero
        while '(' in tokens:
            tokens = self.procesar_parentesis_interno(tokens, instrucciones)
        
        # Procesar los tokens restantes (sin paréntesis)
        self.procesar_tokens_sin_parentesis(tokens, instrucciones)

    def procesar_parentesis_interno(self, tokens, instrucciones):
        """Encuentra el paréntesis más interno y lo procesa"""
        # Encontrar el último '(' (paréntesis más interno)
        ultimo_abre = -1
        for i in range(len(tokens)):
            if tokens[i] == '(':
                ultimo_abre = i
        
        if ultimo_abre == -1:
            return tokens
        
        # Encontrar el ')' correspondiente
        primer_cierra = -1
        for i in range(ultimo_abre + 1, len(tokens)):
            if tokens[i] == ')':
                primer_cierra = i
                break
        
        if primer_cierra == -1:
            return tokens
        
        # Extraer contenido entre paréntesis
        contenido = tokens[ultimo_abre + 1:primer_cierra]
        print(f"Procesando paréntesis interno: {contenido}")
        
        # Procesar el contenido
        self.procesar_tokens_sin_parentesis(contenido, instrucciones)
        
        # Crear nuevo token temporal para representar el resultado
        resultado_temp = f"TEMP{len(instrucciones)}"
        
        # Reemplazar el paréntesis procesado con el token temporal
        nuevos_tokens = tokens[:ultimo_abre] + [resultado_temp] + tokens[primer_cierra + 1:]
        
        return nuevos_tokens

    def procesar_tokens_sin_parentesis(self, tokens, instrucciones):
        """Procesa una secuencia de tokens sin paréntesis"""
        if not tokens:
            return
            
        print(f"Procesando sin paréntesis: {tokens}")
        
        # Procesar operadores por precedencia usando pila
        # Convertir a postfijo y luego generar código
        postfijo = self.convertir_a_postfijo_simple(tokens)
        print(f"Expresión postfijo: {postfijo}")
        
        # Generar código P-Code desde la expresión postfija
        pila_evaluacion = []
        
        for token in postfijo:
            if token in ['*', '/', '+', '-']:
                # Es un operador, necesita dos operandos
                # Los operandos están en el orden correcto en la pila
                op1 = pila_evaluacion.pop() if pila_evaluacion else None
                op2 = pila_evaluacion.pop() if pila_evaluacion else None
                
                # Cargar segundo operando (primero en la expresión)
                if op2 and not op2.startswith('TEMP'):
                    if self.es_numero(op2):
                        instrucciones.append(f"ldc {op2}")
                    else:
                        instrucciones.append(f"lod {op2}")
                
                # Cargar primer operando (segundo en la expresión)  
                if op1 and not op1.startswith('TEMP'):
                    if self.es_numero(op1):
                        instrucciones.append(f"ldc {op1}")
                    else:
                        instrucciones.append(f"lod {op1}")
                
                # Agregar operación
                instrucciones.append(self.mapear_operador_pcode(token))
                
                # El resultado queda en la pila como un TEMP
                temp_name = f"TEMP{len(instrucciones)}"
                pila_evaluacion.append(temp_name)
            else:
                # Es un operando, lo ponemos en la pila
                pila_evaluacion.append(token)

    def convertir_a_postfijo_simple(self, tokens):
        """Convierte una lista de tokens a notación postfija"""
        salida = []
        pila_operadores = []
        
        precedencia = {'*': 2, '/': 2, '+': 1, '-': 1}
        
        for token in tokens:
            if token in precedencia:
                # Es un operador
                while (pila_operadores and 
                       pila_operadores[-1] != '(' and
                       pila_operadores[-1] in precedencia and
                       precedencia[pila_operadores[-1]] >= precedencia[token]):
                    salida.append(pila_operadores.pop())
                pila_operadores.append(token)
            elif token == '(':
                pila_operadores.append(token)
            elif token == ')':
                while pila_operadores and pila_operadores[-1] != '(':
                    salida.append(pila_operadores.pop())
                if pila_operadores:
                    pila_operadores.pop()  # Remover el '('
            else:
                # Es un operando
                salida.append(token)
        
        # Vaciar la pila de operadores
        while pila_operadores:
            salida.append(pila_operadores.pop())
        
        return salida

    def es_numero(self, token):
        """Verifica si un token es un número (entero o decimal)"""
        try:
            float(token)
            return True
        except ValueError:
            return False

    def tokenizar_expresion(self, expresion):
        """Convierte una expresión string en tokens"""
        tokens = []
        i = 0
        while i < len(expresion):
            char = expresion[i]
            if char.isspace():
                i += 1
                continue
            elif char in "+-*/()":
                tokens.append(char)
                i += 1
            elif char.isdigit():
                # Capturar número completo (incluyendo decimales)
                token = ""
                while i < len(expresion) and (expresion[i].isdigit() or expresion[i] == '.'):
                    token += expresion[i]
                    i += 1
                tokens.append(token)
            elif char.isalpha() or char == '_':
                # Capturar variable completa
                token = ""
                while i < len(expresion) and (expresion[i].isalnum() or expresion[i] == '_'):
                    token += expresion[i]
                    i += 1
                tokens.append(token)
            else:
                i += 1
        return tokens

    def mapear_operador_pcode(self, operador):
        mapeo = {
            '+': 'adi',
            '-': 'sbi', 
            '*': 'mpi',
            '/': 'div'
        }
        return mapeo.get(operador, 'unknown')


    def poner_parentesis(self, expresion):
        if isinstance(expresion, str):
            # Usar el tokenizador mejorado que maneja números decimales
            tokens_expr = self.tokenizar_expresion(expresion)
        else:
            tokens_expr = expresion
        
        posfija = self.infija_a_posfija(tokens_expr)
        parentetizada = self.posfija_a_parentetizada(posfija)
        
        return parentetizada
    
    def obtener_precedencia(self, operador):
        for prec, ops in self.jerarquia:
            if operador in ops:
                return prec
        return 0
    
    def es_operador(self, caracter):
        return caracter in self.operadores
    
    def infija_a_posfija(self, tokens):
        salida = []
        pila_operadores = []
        
        for token in tokens:
            if self.es_operador(token):
                while (pila_operadores and 
                       pila_operadores[-1] != '(' and
                       self.obtener_precedencia(pila_operadores[-1]) >= self.obtener_precedencia(token)):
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
    
    def posfija_a_parentetizada(self, posfija):
        pila = []
        
        for token in posfija:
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

    def mostrar_pcode_ventana(self):
        """Muestra una ventana con las instrucciones P-CODE para cada operación"""
        import tkinter as tk
        from tkinter import ttk

        root = tk.Toplevel()
        root.title("P-CODE")
        root.geometry("700x800")  # Hacer la tabla más larga
        root.configure(bg="#f7f9fc")

        style = ttk.Style(root)
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('Treeview', font=('Consolas', 10), rowheight=26, background='#ffffff', fieldbackground='#ffffff')
        style.configure('Treeview.Heading', font=('Segoe UI', 10, 'bold'), background='#e6eef8')
        style.map('Treeview', background=[('selected', '#cde7ff')])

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

        for idx, operacion_info in enumerate(self.instrucciones_pcode):
            # Frame para cada operación
            frame_op = ttk.LabelFrame(scrollable_frame, text=f"Operación {idx + 1}: {operacion_info['operacion']}")
            frame_op.pack(pady=10, padx=6, fill='both', expand=True)

            cols = ("Instrucción",)
            tree = ttk.Treeview(frame_op, columns=cols, show='headings', selectmode='browse')

            tree.heading('Instrucción', text='Instrucción P-CODE')

            tree.column('Instrucción', width=600, anchor='w')  # Columna más ancha

            # Aplicar colores similares a notación polaca
            tree.tag_configure('lda', background='#e8f5e8', foreground='#2d5016')  # Verde claro para lda
            tree.tag_configure('ldc', background='#e1f5fe', foreground='#01579b')  # Azul claro para ldc
            tree.tag_configure('operacion', background='#fce4ec', foreground='#880e4f')  # Rosa para operaciones
            tree.tag_configure('sto', background='#fff2cc', foreground='#7c6b00')  # Amarillo para sto
            tree.tag_configure('default', background='#f3e5f5', foreground='#4a148c')  # Morado para otros

            for linea, instruccion in enumerate(operacion_info['instrucciones'], 1):
                # Asignar colores basados en el tipo de instrucción
                if instruccion.startswith('lda'):
                    tag = 'lda'
                elif instruccion.startswith('ldc'):
                    tag = 'ldc'
                elif instruccion in ['adi', 'sbi', 'mpi', 'div']:
                    tag = 'operacion'
                elif instruccion.startswith('sto'):
                    tag = 'sto'
                else:
                    tag = 'default'
                    
                tree.insert('', 'end', values=(instruccion,), tags=(tag,))


            tree.pack(pady=(6,8), padx=6, fill='both', expand=True)

        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=14)
        btn_cerrar = tk.Button(btn_frame, text='Cerrar', command=root.destroy, font=('Segoe UI', 11, 'bold'), bg='#ff6b6b', fg='white', padx=10, pady=6, bd=0)
        btn_cerrar.pack()

        root.mainloop()
