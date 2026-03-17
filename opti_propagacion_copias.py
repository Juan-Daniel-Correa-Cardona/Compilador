import tkinter as tk
from tkinter import ttk, scrolledtext
import re

class OptimizadorPropagacionCopias:
    def __init__(self, contenido, tokens, tokens_tipo):
        """
        Inicializa el optimizador de propagación de copias
        Elimina asignaciones como y = x y reemplaza y con x en el resto del código
        """
        self.contenido = contenido
        self.tokens = tokens.copy()
        self.tokens_tipo = tokens_tipo.copy()
        self.oper_arit = []
        self.asignaciones_copia = []  # Lista de (variable_destino, variable_origen)
        self.tokens_optimizados = []
        self.tokens_tipo_optimizados = []
        self.contenido_optimizado = ""
        
        # Ejecutar el análisis y optimización
        self.analizar(mostrar_ventana=False)
    
    def analizar(self, mostrar_ventana=True):
        """Método principal que ejecuta todo el proceso de optimización"""
        print("=== INICIANDO OPTIMIZACIÓN POR PROPAGACIÓN DE COPIAS ===")
        print(f"Tokens originales: {self.tokens}")
        
        self.ver_oper_arit()
        self.detectar_asignaciones_copia()
        self.optimizar_propagacion()
        self.reconstruir_contenido()
        self.mostrar_resultados()

    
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
    
    def es_numero(self, token):
        """Verifica si un token es un número"""
        try:
            int(token)
            return True
        except ValueError:
            try:
                float(token)
                return True
            except ValueError:
                return False
    
    def es_variable(self, token):
        """Verifica si un token es una variable (identificador)"""
        operadores = ["+", "-", "*", "/", "=", ";", "INICIA", "ACABA", ",", '"']
        palabras_reservadas = ["ENTERO", "DECIMAL", "CARACTER", "CADENA", "BOOLEANO", "MOSTRAR", "GUARDAR"]
        return token not in operadores and token not in palabras_reservadas and not self.es_numero(token)
    
    def detectar_asignaciones_copia(self):
        """
        Detecta asignaciones del tipo y = x donde y copia directamente el valor de x
        Ya no es necesario pre-detectar, se hace durante la optimización
        """
        print("Detección de asignaciones se realiza durante la optimización")
    


    def optimizar_propagacion(self):
        """
        Aplica la optimización de propagación de copias correctamente.
        
        IMPORTANTE: No eliminamos asignaciones de copia redundantes inmediatamente.
        Solo las marcamos y las eliminamos si el origen NO cambia después.
        
        Reglas:
        1. b = a (primera vez) → se elimina y propaga
        2. b = a (segunda vez, redundante) → se MARCA pero NO se elimina aún
        3. Si después a cambia → la segunda b = a era NECESARIA, se mantiene
        4. Si después a NO cambia → la segunda b = a era redundante, se elimina
        """
        self.tokens_optimizados = self.tokens.copy()
        
        # Diccionario: variable -> variable_origen
        copias_activas = {}
        
        # Lista de asignaciones de copia: (posicion, var_destino, var_origen, es_primera)
        asignaciones_copia = []
        
        i = 0
        
        # PASO 1: Identificar todas las asignaciones y marcar copias
        while i < len(self.tokens_optimizados) - 3:
            token = self.tokens_optimizados[i]
            
            # Detectar asignación: var = expr;
            if (i + 2 < len(self.tokens_optimizados) and 
                self.es_variable(token) and 
                self.tokens_optimizados[i + 1] == "="):
                
                var_destino = token
                pos_inicio_expr = i + 2
                
                # Encontrar el punto y coma
                pos_puntocoma = pos_inicio_expr
                while pos_puntocoma < len(self.tokens_optimizados) and self.tokens_optimizados[pos_puntocoma] != ";":
                    pos_puntocoma += 1
                
                # Obtener la expresión completa
                expresion = self.tokens_optimizados[pos_inicio_expr:pos_puntocoma]
                
                # CASO 1: Asignación de copia simple (var = var2;)
                if len(expresion) == 1 and self.es_variable(expresion[0]):
                    var_origen = expresion[0]
                    
                    # Resolver cadenas: si var_origen es copia de otra, usar la original
                    var_real = copias_activas.get(var_origen, var_origen)
                    
                    # Verificar si es primera asignación de copia o repetida
                    es_primera = var_destino not in copias_activas or copias_activas[var_destino] != var_real
                    
                    if es_primera:
                        print(f"✓ Nueva asignación de copia: {var_destino} = {var_real} en posición {i}")
                    else:
                        print(f"⚠ Asignación redundante (temporal): {var_destino} = {var_real} en posición {i}")
                    
                    # Guardar la asignación con su información
                    asignaciones_copia.append((i, pos_puntocoma + 1, var_destino, var_real, es_primera))
                    
                    # Actualizar el registro de copias activas
                    copias_activas[var_destino] = var_real
                
                # CASO 2: Asignación con expresión (var = expr;)
                else:
                    # Esta asignación ANIQUILA copias
                    if var_destino in copias_activas:
                        print(f"✗ Aniquilada: {var_destino} (reasignación)")
                        del copias_activas[var_destino]
                    
                    # También aniquila copias donde var_destino era el origen
                    copias_a_eliminar = []
                    for copia, origen in list(copias_activas.items()):
                        if origen == var_destino:
                            copias_a_eliminar.append(copia)
                    
                    for copia in copias_a_eliminar:
                        print(f"✗ Aniquilada: {copia} (su origen {var_destino} cambió)")
                        del copias_activas[copia]
                
                i = pos_puntocoma + 1
                continue
            
            i += 1
        
        # PASO 2: Decidir qué asignaciones de copia eliminar
        indices_a_eliminar = []
        
        for idx, (pos_inicio, pos_fin, var_destino, var_origen, es_primera) in enumerate(asignaciones_copia):
            if es_primera:
                # Primera asignación: siempre se elimina
                print(f"→ Eliminar primera asignación: {var_destino} = {var_origen}")
                indices_a_eliminar.append((pos_inicio, pos_fin))
            else:
                # Asignación redundante: verificar si el origen cambia después
                origen_cambia = self.origen_cambia_despues(var_origen, pos_fin, asignaciones_copia, idx)
                
                if origen_cambia:
                    print(f"→ Mantener asignación: {var_destino} = {var_origen} (origen cambia después)")
                else:
                    print(f"→ Eliminar asignación redundante: {var_destino} = {var_origen} (origen no cambia)")
                    indices_a_eliminar.append((pos_inicio, pos_fin))
        
        # PASO 3: Propagar las copias en el código
        for pos_inicio, pos_fin, var_destino, var_origen, es_primera in asignaciones_copia:
            # Propagar desde después de la asignación hasta que se aniquile
            self.propagar_copia_hasta_aniquilacion(var_destino, var_origen, pos_fin)
        
        # PASO 4: Eliminar asignaciones marcadas (de atrás hacia adelante)
        for inicio, fin in reversed(indices_a_eliminar):
            print(f"Eliminando tokens {inicio}:{fin}")
            del self.tokens_optimizados[inicio:fin]
        
        print(f"\n✓ Tokens optimizados finales: {self.tokens_optimizados}")
    
    def origen_cambia_despues(self, var_origen, pos_actual, asignaciones_copia, idx_actual):
        """
        Verifica si var_origen se reasigna después de pos_actual
        """
        # Buscar en el resto de tokens después de pos_actual
        i = pos_actual
        while i < len(self.tokens_optimizados) - 3:
            if (self.es_variable(self.tokens_optimizados[i]) and
                self.tokens_optimizados[i] == var_origen and
                self.tokens_optimizados[i + 1] == "="):
                
                # Encontrar la expresión
                pos_expr = i + 2
                pos_pc = pos_expr
                while pos_pc < len(self.tokens_optimizados) and self.tokens_optimizados[pos_pc] != ";":
                    pos_pc += 1
                
                expresion = self.tokens_optimizados[pos_expr:pos_pc]
                
                # Si es una expresión (no solo una copia simple), el origen cambia
                if not (len(expresion) == 1 and self.es_variable(expresion[0])):
                    print(f"  ↪ Origen {var_origen} cambia en posición {i}")
                    return True
            
            i += 1
        
        return False
    
    def propagar_copia_hasta_aniquilacion(self, var_destino, var_origen, pos_inicio):
        """
        Propaga var_origen en lugar de var_destino desde pos_inicio hasta que se aniquile
        """
        i = pos_inicio
        while i < len(self.tokens_optimizados):
            # Si encontramos una reasignación de var_destino o var_origen, detenerse
            if (i + 1 < len(self.tokens_optimizados) and
                self.tokens_optimizados[i + 1] == "=" and
                (self.tokens_optimizados[i] == var_destino or self.tokens_optimizados[i] == var_origen)):
                
                # Verificar si es una asignación con expresión (no copia simple)
                pos_expr = i + 2
                pos_pc = pos_expr
                while pos_pc < len(self.tokens_optimizados) and self.tokens_optimizados[pos_pc] != ";":
                    pos_pc += 1
                
                expresion = self.tokens_optimizados[pos_expr:pos_pc]
                
                # Si no es copia simple, la propagación se aniquila
                if not (len(expresion) == 1 and self.es_variable(expresion[0])):
                    print(f"  ⊗ Propagación aniquilada en posición {i}")
                    return
            
            # Propagar en usos (no en declaraciones ni en lado izquierdo de asignaciones)
            if (self.tokens_optimizados[i] == var_destino and
                (i == 0 or self.tokens_optimizados[i - 1] not in ["ENTERO", "DECIMAL", "CARACTER", "CADENA", "BOOLEANO", ","]) and
                (i + 1 >= len(self.tokens_optimizados) or self.tokens_optimizados[i + 1] != "=")):
                
                print(f"  ⇒ Propagando: {var_destino} -> {var_origen} en posición {i}")
                self.tokens_optimizados[i] = var_origen
            
            i += 1
    

    
    def reconstruir_contenido(self):
        """Reconstruye el contenido del código fuente con las optimizaciones aplicadas"""
        # Reconstruir línea por línea basado en tokens_optimizados
        contenido_reconstruido = ""
        i = 0
        
        while i < len(self.tokens_optimizados):
            token = self.tokens_optimizados[i]
            
            if token == "INICIA":
                contenido_reconstruido += "INICIA\n"
            elif token == "ACABA":
                contenido_reconstruido += "ACABA"
            elif token in ["ENTERO", "DECIMAL", "CARACTER", "CADENA", "BOOLEANO"]:
                # Manejar declaraciones de variables
                contenido_reconstruido += token + " "
                i += 1
                while i < len(self.tokens_optimizados) and self.tokens_optimizados[i] != ";":
                    contenido_reconstruido += self.tokens_optimizados[i]
                    if i + 1 < len(self.tokens_optimizados) and self.tokens_optimizados[i + 1] != ";":
                        contenido_reconstruido += ""
                    i += 1
                if i < len(self.tokens_optimizados):
                    contenido_reconstruido += ";\n"
            elif token == "MOSTRAR":
                # Manejar MOSTRAR
                contenido_reconstruido += "MOSTRAR "
                i += 1
                while i < len(self.tokens_optimizados) and self.tokens_optimizados[i] != ";":
                    if self.tokens_optimizados[i].startswith('"') and self.tokens_optimizados[i].endswith('"'):
                        contenido_reconstruido += self.tokens_optimizados[i]
                    else:
                        contenido_reconstruido += self.tokens_optimizados[i]
                    if (i + 1 < len(self.tokens_optimizados) and 
                        self.tokens_optimizados[i + 1] != ";" and
                        self.tokens_optimizados[i] != ","):
                        contenido_reconstruido += ""
                    i += 1
                if i < len(self.tokens_optimizados):
                    contenido_reconstruido += ";\n"
            elif token == "GUARDAR":
                # Manejar GUARDAR
                contenido_reconstruido += "GUARDAR "
                i += 1
                while i < len(self.tokens_optimizados) and self.tokens_optimizados[i] != ";":
                    contenido_reconstruido += self.tokens_optimizados[i]
                    i += 1
                if i < len(self.tokens_optimizados):
                    contenido_reconstruido += ";\n"
            elif self.es_variable(token) and i + 1 < len(self.tokens_optimizados) and self.tokens_optimizados[i + 1] == "=":
                # Manejar asignaciones
                contenido_reconstruido += token + " = "
                i += 2
                while i < len(self.tokens_optimizados) and self.tokens_optimizados[i] != ";":
                    contenido_reconstruido += self.tokens_optimizados[i]
                    if (i + 1 < len(self.tokens_optimizados) and 
                        self.tokens_optimizados[i + 1] != ";" and
                        self.tokens_optimizados[i + 1] not in ["+", "-", "*", "/"]):
                        contenido_reconstruido += " "
                    i += 1
                if i < len(self.tokens_optimizados):
                    contenido_reconstruido += ";\n"
            i += 1
        
        self.contenido_optimizado = contenido_reconstruido
        print(f"Contenido optimizado con reglas KILL:\n{self.contenido_optimizado}")
    
    def mostrar_resultados(self):
        """Muestra los resultados en una ventana"""
        ventana = tk.Toplevel()
        ventana.title("Optimización -- Propagación de Copias")
        ventana.geometry("1200x600")
        ventana.config(bg="#f0f8ff")
        
        # Frame principal
        main_frame = tk.Frame(ventana, bg="#f0f8ff")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        titulo = tk.Label(main_frame, text="OPTIMIZACIÓN", 
                         font=("Arial", 16, "bold"), bg="#f0f8ff", fg="#2c3e50")
        titulo.pack(pady=(0, 20))
        
        # Frame para comparación lado a lado
        comparacion_frame = tk.Frame(main_frame, bg="#f0f8ff")
        comparacion_frame.pack(fill="both", expand=True)
        
        # Código original
        frame_original = tk.Frame(comparacion_frame, bg="#fff2f2", relief="ridge", bd=2)
        frame_original.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(frame_original, text="CÓDIGO ORIGINAL", font=("Arial", 12, "bold"), 
                bg="#fff2f2", fg="#c0392b").pack(pady=10)
        
        texto_original = scrolledtext.ScrolledText(frame_original, height=20, font=("Consolas", 10))
        texto_original.pack(fill="both", expand=True, padx=10, pady=10)
        texto_original.insert("1.0", self.contenido)
        texto_original.config(state="disabled")
        
        # Código optimizado
        frame_optimizado = tk.Frame(comparacion_frame, bg="#f2fff2", relief="ridge", bd=2)
        frame_optimizado.pack(side="left", fill="both", expand=True, padx=(10, 0))
        
        tk.Label(frame_optimizado, text="CÓDIGO OPTIMIZADO", font=("Arial", 12, "bold"), 
                bg="#f2fff2", fg="#27ae60").pack(pady=10)
        
        texto_optimizado = scrolledtext.ScrolledText(frame_optimizado, height=20, font=("Consolas", 10))
        texto_optimizado.pack(fill="both", expand=True, padx=10, pady=10)
        texto_optimizado.insert("1.0", self.contenido_optimizado)
        texto_optimizado.config(state="disabled")
        
        # Botón cerrar
        tk.Button(main_frame, text="Cerrar", command=ventana.destroy,
                 font=("Arial", 12, "bold"), bg="#e74c3c", fg="white",
                 padx=20, pady=5).pack(pady=20)
    
    def obtener_codigo_optimizado(self):
        """Retorna el código optimizado"""
        return self.contenido_optimizado
    
    def obtener_tokens_optimizados(self):
        """Retorna los tokens optimizados"""
        return self.tokens_optimizados
    
    def obtener_tokens_tipo_optimizados(self):
        """Retorna los tokens_tipo optimizados"""
        # Reconstruir tokens_tipo basado en tokens_optimizados
        self.tokens_tipo_optimizados = []
        
        for token in self.tokens_optimizados:
            # Buscar el token en tokens_tipo original
            tipo_encontrado = None
            for token_orig, tipo, renglon in self.tokens_tipo:
                if token_orig == token:
                    tipo_encontrado = (token, tipo, renglon)
                    break
            
            # Si no se encuentra, asignar tipo por defecto
            if tipo_encontrado is None:
                if self.es_numero(token):
                    tipo_encontrado = (token, "Número", 1)
                elif token in ["+", "-", "*", "/", "="]:
                    tipo_encontrado = (token, "Operador", 1)
                elif token == ";":
                    tipo_encontrado = (token, "Carácter", 1)
                else:
                    tipo_encontrado = (token, "Identificador", 1)
            
            self.tokens_tipo_optimizados.append(tipo_encontrado)
        
        return self.tokens_tipo_optimizados



# Ejemplo de uso y prueba
if __name__ == "__main__":
    # Código de ejemplo para probar REDUCCIÓN DE POTENCIAS
    codigo_ejemplo = """INICIA
ENTERO a, b, c, d, e, f, g, h;
MOSTRAR "Dame a:";
GUARDAR a;
MOSTRAR "Dame b:";
GUARDAR b;
MOSTRAR "Dame c:";
GUARDAR c;
d = a * 1;
e = b + 0;
f = c - 0;
g = d * 2;
h = g / 1;
a = h * 1;
MOSTRAR "a:", a;
MOSTRAR "b:", b;
MOSTRAR "c:", c;
MOSTRAR "d:", d;
MOSTRAR "e:", e;
MOSTRAR "f:", f;
MOSTRAR "g:", g;
MOSTRAR "h:", h;
ACABA"""

    # Tokens de ejemplo (simulados)
    tokens_ejemplo = [
        'INICIA', 'ENTERO', 'a', ',', 'b', ',', 'c', ',', 'd', ',', 'e', ',', 'f', ',', 'g', ',', 'h', ';',
        'MOSTRAR', '"Dame a:"', ';',
        'GUARDAR', 'a', ';',
        'MOSTRAR', '"Dame b:"', ';',
        'GUARDAR', 'b', ';',
        'MOSTRAR', '"Dame c:"', ';',
        'GUARDAR', 'c', ';',
        'd', '=', 'a', '*', '1', ';',
        'e', '=', 'b', '+', '0', ';',
        'f', '=', 'c', '-', '0', ';',
        'g', '=', 'd', '*', '2', ';',
        'h', '=', 'g', '/', '1', ';',
        'a', '=', 'h', '*', '1', ';',
        'MOSTRAR', '"a:"', ',', 'a', ';',
        'MOSTRAR', '"b:"', ',', 'b', ';',
        'MOSTRAR', '"c:"', ',', 'c', ';',
        'MOSTRAR', '"d:"', ',', 'd', ';',
        'MOSTRAR', '"e:"', ',', 'e', ';',
        'MOSTRAR', '"f:"', ',', 'f', ';',
        'MOSTRAR', '"g:"', ',', 'g', ';',
        'MOSTRAR', '"h:"', ',', 'h', ';',
        'ACABA'
    ]

    # Tokens tipo de ejemplo (simulados)
    tokens_tipo_ejemplo = [
        ('INICIA', 'Palabra Reservada', 1),
        ('ENTERO', 'Palabra Reservada', 2),
        ('a', 'Identificador', 2), (',', 'Carácter', 2),
        ('b', 'Identificador', 2), (',', 'Carácter', 2),
        ('c', 'Identificador', 2), (',', 'Carácter', 2),
        ('d', 'Identificador', 2), (',', 'Carácter', 2),
        ('e', 'Identificador', 2), (',', 'Carácter', 2),
        ('f', 'Identificador', 2), (',', 'Carácter', 2),
        ('g', 'Identificador', 2), (',', 'Carácter', 2),
        ('h', 'Identificador', 2), (';', 'Carácter', 2),

        ('MOSTRAR', 'Palabra Reservada', 3), ('"Dame a:"', 'Cadena', 3), (';', 'Carácter', 3),
        ('GUARDAR', 'Palabra Reservada', 4), ('a', 'Identificador', 4), (';', 'Carácter', 4),

        ('MOSTRAR', 'Palabra Reservada', 5), ('"Dame b:"', 'Cadena', 5), (';', 'Carácter', 5),
        ('GUARDAR', 'Palabra Reservada', 6), ('b', 'Identificador', 6), (';', 'Carácter', 6),

        ('MOSTRAR', 'Palabra Reservada', 7), ('"Dame c:"', 'Cadena', 7), (';', 'Carácter', 7),
        ('GUARDAR', 'Palabra Reservada', 8), ('c', 'Identificador', 8), (';', 'Carácter', 8),

        ('d', 'Identificador', 9), ('=', 'Operador', 9), ('a', 'Identificador', 9), ('*', 'Operador', 9), ('1', 'Número', 9), (';', 'Carácter', 9),
        ('e', 'Identificador', 10), ('=', 'Operador', 10), ('b', 'Identificador', 10), ('+', 'Operador', 10), ('0', 'Número', 10), (';', 'Carácter', 10),
        ('f', 'Identificador', 11), ('=', 'Operador', 11), ('c', 'Identificador', 11), ('-', 'Operador', 11), ('0', 'Número', 11), (';', 'Carácter', 11),
        ('g', 'Identificador', 12), ('=', 'Operador', 12), ('d', 'Identificador', 12), ('*', 'Operador', 12), ('2', 'Número', 12), (';', 'Carácter', 12),
        ('h', 'Identificador', 13), ('=', 'Operador', 13), ('g', 'Identificador', 13), ('/', 'Operador', 13), ('1', 'Número', 13), (';', 'Carácter', 13),
        ('a', 'Identificador', 14), ('=', 'Operador', 14), ('h', 'Identificador', 14), ('*', 'Operador', 14), ('1', 'Número', 14), (';', 'Carácter', 14),

        ('MOSTRAR', 'Palabra Reservada', 15), ('"a:"', 'Cadena', 15), (',', 'Carácter', 15), ('a', 'Identificador', 15), (';', 'Carácter', 15),
        ('MOSTRAR', 'Palabra Reservada', 16), ('"b:"', 'Cadena', 16), (',', 'Carácter', 16), ('b', 'Identificador', 16), (';', 'Carácter', 16),
        ('MOSTRAR', 'Palabra Reservada', 17), ('"c:"', 'Cadena', 17), (',', 'Carácter', 17), ('c', 'Identificador', 17), (';', 'Carácter', 17),
        ('MOSTRAR', 'Palabra Reservada', 18), ('"d:"', 'Cadena', 18), (',', 'Carácter', 18), ('d', 'Identificador', 18), (';', 'Carácter', 18),
        ('MOSTRAR', 'Palabra Reservada', 19), ('"e:"', 'Cadena', 19), (',', 'Carácter', 19), ('e', 'Identificador', 19), (';', 'Carácter', 19),
        ('MOSTRAR', 'Palabra Reservada', 20), ('"f:"', 'Cadena', 20), (',', 'Carácter', 20), ('f', 'Identificador', 20), (';', 'Carácter', 20),
        ('MOSTRAR', 'Palabra Reservada', 21), ('"g:"', 'Cadena', 21), (',', 'Carácter', 21), ('g', 'Identificador', 21), (';', 'Carácter', 21),
        ('MOSTRAR', 'Palabra Reservada', 22), ('"h:"', 'Cadena', 22), (',', 'Carácter', 22), ('h', 'Identificador', 22), (';', 'Carácter', 22),

        ('ACABA', 'Palabra Reservada', 23)
    ]

    print("=== PRUEBA DE OPTIMIZACIÓN REDUCCIÓN DE POTENCIAS ===")
    print("Código original:")
    print(codigo_ejemplo)
    print("\nTokens originales:")
    print(tokens_ejemplo)
    
    # Crear la ventana principal de tkinter para que funcionen las ventanas emergentes
    root = tk.Tk()
    root.withdraw()  # Ocultar la ventana principal
    
    # Ejecutar optimización de reducción de potencias
    print("Probando Reducción de Potencias:")
    optimizador = OptimizadorPropagacionCopias(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()
