class Puto_codigo:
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
                
                print(f"Expresión derecha: {expresion_derecha}")
                posfija = self.infija_a_posfija(expresion_derecha)
                print(f"Postfija: {posfija}")
                
                instrucciones = []
                
                instrucciones.append(f"lda {variable_destino}")

                for token in posfija:
                    print(f"Procesando token: '{token}' - es dígito: {token.isdigit()}")
                    if token.isdigit(): 
                        instrucciones.append(f"ldc {token}")
                    elif token in ["+", "-", "*", "/"]:  # Es un operador
                        instrucciones.append(self.mapear_operador_pcode(token))
                    else:  # Es una variable (puede contener números como n1, n2, etc.)
                        instrucciones.append(f"lod {token}")
                
                instrucciones.append("sto")
                
                operacion_info = {
                    'operacion': ' '.join(operacion),
                    'instrucciones': instrucciones
                }
                self.instrucciones_pcode.append(operacion_info)
                
                for instr in instrucciones:
                    print(instr)
                print()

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
            tokens_expr = expresion.replace(" ", "").replace("+", " + ").replace("-", " - ").replace("*", " * ").replace("/", " / ")
            tokens_expr = [t for t in tokens_expr.split() if t]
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
        root.geometry("560x800")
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

            tree.column('Instrucción', width=500, anchor='w')

            tree.tag_configure('odd', background='#ffffff')
            tree.tag_configure('even', background='#f3f6fb')

            for linea, instruccion in enumerate(operacion_info['instrucciones'], 1):
                tag = 'even' if linea % 2 == 0 else 'odd'
                tree.insert('', 'end', values=(instruccion,), tags=(tag,))


            tree.pack(pady=(6,8), padx=6, fill='both', expand=True)

        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(pady=14)
        btn_cerrar = tk.Button(btn_frame, text='Cerrar', command=root.destroy, font=('Segoe UI', 11, 'bold'), bg='#ff6b6b', fg='white', padx=10, pady=6, bd=0)
        btn_cerrar.pack()

        root.mainloop()
