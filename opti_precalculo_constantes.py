import tkinter as tk
from tkinter import ttk, scrolledtext
import re

class OptimizadorPrecalculoExpresiones:
    """
    Optimizador que precalcula expresiones cuando se conocen todos los valores involucrados.
    Regla: Solo optimiza si TODOS los operandos tienen valores conocidos (todo o nada).
    """
    
    def __init__(self, contenido, tokens, tokens_tipo):
        self.contenido = contenido
        self.tokens = tokens
        self.tokens_tipo = tokens_tipo
        self.tokens_optimizados = []
        self.contenido_optimizado = ""
        self.valores_variables = {}  # Diccionario para rastrear valores conocidos
        
        print("=== INICIANDO OPTIMIZACIÓN: PRECÁLCULO DE EXPRESIONES CONSTANTES ===")
        print(f"Contenido original:\n{self.contenido}")
        print(f"Tokens originales: {self.tokens}")
        
        self.analizar(mostrar_ventana=False)
    
    def analizar(self, mostrar_ventana=True):
        """Analiza el código y aplica precálculo de expresiones constantes"""
        self.rastrear_valores_variables()
        self.precalcular_expresiones()
        self.reconstruir_contenido()
        self.mostrar_resultados()

    
    def es_numero(self, token):
        """Verifica si un token es un número"""
        try:
            float(token)
            return True
        except ValueError:
            return False
    
    def es_variable(self, token):
        """Verifica si un token es una variable (identificador)"""
        operadores = ["+", "-", "*", "/", "=", ";", "INICIA", "ACABA", ",", '"', "'"]
        palabras_reservadas = ["ENTERO", "DECIMAL", "CARACTER", "CADENA", "BOOLEANO", "MOSTRAR", "GUARDAR"]
        return (token not in operadores and 
                token not in palabras_reservadas and 
                not self.es_numero(token) and
                not token.startswith('"') and
                not token.startswith("'"))
    
    def rastrear_valores_variables(self):
        """
        Rastrea los valores de las variables a medida que se asignan
        Considera:
        - Asignaciones directas: variable = número
        - Asignaciones de variable a variable: b = a (si a tiene valor conocido)
        """
        print("\n--- RASTREANDO VALORES DE VARIABLES ---")
        
        i = 0
        while i < len(self.tokens) - 2:
            # Buscar patrón: variable = número ;
            if (i + 3 < len(self.tokens) and
                self.es_variable(self.tokens[i]) and
                self.tokens[i + 1] == "=" and
                self.es_numero(self.tokens[i + 2]) and
                self.tokens[i + 3] == ";"):
                
                variable = self.tokens[i]
                valor = float(self.tokens[i + 2])
                self.valores_variables[variable] = valor
                print(f"Variable {variable} = {valor}")
            
            # Buscar patrón: variable = otra_variable ; (propagación de valores)
            elif (i + 3 < len(self.tokens) and
                  self.es_variable(self.tokens[i]) and
                  self.tokens[i + 1] == "=" and
                  self.es_variable(self.tokens[i + 2]) and
                  self.tokens[i + 3] == ";"):
                
                variable_destino = self.tokens[i]
                variable_origen = self.tokens[i + 2]
                
                if variable_origen in self.valores_variables:
                    valor = self.valores_variables[variable_origen]
                    self.valores_variables[variable_destino] = valor
                    print(f"Variable {variable_destino} = {variable_origen} = {valor}")
                else:
                    print(f"Variable {variable_destino} = {variable_origen} (valor desconocido)")
            
            i += 1
        
        print(f"Valores conocidos finales: {self.valores_variables}")
    
    def precalcular_expresiones(self):
        """
        Busca expresiones aritméticas y las precalcula si todos los operandos son conocidos
        Reglas:
        1. Mínimo debe haber una operación (2 operandos con un operador)
        2. TODOS los valores deben ser conocidos (regla todo o nada)
        3. No optimiza asignaciones simples (a = b), pero sí las rastrea
        4. Respeta jerarquía de operaciones (* y / antes que + y -)
        """
        print("\n--- PRECALCULANDO EXPRESIONES ---")
        self.tokens_optimizados = self.tokens.copy()
        
        # Hacer múltiples pasadas hasta que no haya más optimizaciones
        optimizaciones_realizadas = True
        pasada = 1
        
        while optimizaciones_realizadas:
            print(f"\n--- Pasada {pasada} ---")
            optimizaciones_realizadas = False
            
            i = 0
            while i < len(self.tokens_optimizados) - 4:
                # Buscar patrón: variable = expresión ;
                if (i + 2 < len(self.tokens_optimizados) and
                    self.es_variable(self.tokens_optimizados[i]) and
                    self.tokens_optimizados[i + 1] == "="):
                    
                    variable_destino = self.tokens_optimizados[i]
                    
                    # Encontrar el final de la expresión (hasta el ;)
                    fin_expresion = i + 2
                    while (fin_expresion < len(self.tokens_optimizados) and 
                           self.tokens_optimizados[fin_expresion] != ";"):
                        fin_expresion += 1
                    
                    if fin_expresion >= len(self.tokens_optimizados):
                        i += 1
                        continue
                    
                    # Extraer la expresión completa
                    expresion = self.tokens_optimizados[i + 2:fin_expresion]
                    
                    print(f"Analizando expresión: {variable_destino} = {' '.join(expresion)}")
                    
                    # CASO ESPECIAL: Asignación simple de variable a variable (propagar valor)
                    if (len(expresion) == 1 and 
                        self.es_variable(expresion[0]) and 
                        expresion[0] in self.valores_variables):
                        
                        valor = self.valores_variables[expresion[0]]
                        self.valores_variables[variable_destino] = valor
                        print(f"  ℹ️  Asignación simple: {variable_destino} = {expresion[0]} = {valor} (propagando valor)")
                        i += 1
                        continue
                    
                    # REGLA 1: No optimizar asignaciones simples (a = b) o asignaciones directas (a = 5)
                    if len(expresion) == 1:
                        # Si es número directo, rastrear el valor
                        if self.es_numero(expresion[0]):
                            valor = float(expresion[0])
                            self.valores_variables[variable_destino] = valor
                            print(f"  ℹ️  Asignación directa: {variable_destino} = {valor}")
                        print(f"  ❌ Asignación simple - NO se optimiza (mínimo debe haber 2 operandos con operador)")
                        i += 1
                        continue
                    
                    # REGLA 2: Verificar que haya al menos un operador
                    tiene_operador = any(token in ['+', '-', '*', '/'] for token in expresion)
                    if not tiene_operador:
                        print(f"  ❌ No hay operadores - NO se optimiza")
                        i += 1
                        continue
                    
                    # REGLA 3: Verificar si podemos precalcular (TODOS los valores conocidos - regla todo o nada)
                    if self.puede_precalcular_expresion_completa(expresion):
                        valor_resultado = self.evaluar_expresion_con_jerarquia(expresion)
                        
                        if valor_resultado is not None:
                            print(f"  ✅ Precalculando: {' '.join(expresion)} = {valor_resultado}")
                            
                            # Reemplazar toda la expresión con el resultado
                            resultado_str = str(int(valor_resultado) if valor_resultado.is_integer() else valor_resultado)
                            self.tokens_optimizados[i + 2:fin_expresion] = [resultado_str]
                            
                            # Actualizar valor conocido de la variable destino
                            self.valores_variables[variable_destino] = valor_resultado
                            print(f"  Variable {variable_destino} ahora vale {valor_resultado}")
                            
                            optimizaciones_realizadas = True
                            
                            # Ajustar el índice porque hemos cambiado la longitud de la lista
                            i = i + 3  # Saltar la asignación completada
                            continue
                    else:
                        print(f"  ❌ NO se puede precalcular - al menos un operando tiene valor desconocido (regla: todo o nada)")
                
                i += 1
            
            pasada += 1
        
        print(f"\nTokens optimizados: {self.tokens_optimizados}")
    
    def puede_precalcular_expresion_completa(self, expresion):
        """
        Verifica si se pueden conocer los valores de todos los elementos en una expresión
        """
        print(f"  Verificando expresión: {expresion}")
        
        for token in expresion:
            if token in ["+", "-", "*", "/"]:
                continue  # Los operadores están bien
            
            valor = self.obtener_valor_operando(token)
            if valor is None:
                print(f"  Token '{token}' tiene valor desconocido")
                return False
            else:
                print(f"  Token '{token}' = {valor}")
        
        print(f"  ✅ Todos los valores son conocidos")
        return True
    
    def evaluar_expresion_con_jerarquia(self, expresion):
        """
        Evalúa una expresión aritmética respetando la jerarquía de operaciones
        Primero multiplica y divide, luego suma y resta
        """
        try:
            if len(expresion) == 1:
                return self.obtener_valor_operando(expresion[0])
            
            # Convertir la expresión a valores numéricos
            valores = []
            for token in expresion:
                if token in ['+', '-', '*', '/']:
                    valores.append(token)
                else:
                    valor = self.obtener_valor_operando(token)
                    if valor is None:
                        return None
                    valores.append(valor)
            
            print(f"    Evaluando: {valores}")
            
            # Primero resolver * y /
            i = 0
            while i < len(valores):
                if i > 0 and i < len(valores) - 1 and valores[i] in ['*', '/']:
                    operador = valores[i]
                    operando_izq = valores[i - 1]
                    operando_der = valores[i + 1]
                    
                    if operador == '*':
                        resultado = operando_izq * operando_der
                    else:  # '/'
                        if operando_der == 0:
                            print("    ❌ Error: División por cero")
                            return None
                        resultado = operando_izq / operando_der
                    
                    print(f"    Paso: {operando_izq} {operador} {operando_der} = {resultado}")
                    # Reemplazar los 3 elementos con el resultado
                    valores = valores[:i-1] + [resultado] + valores[i+2:]
                    i = 0  # Reiniciar búsqueda
                else:
                    i += 1
            
            # Luego resolver + y -
            i = 0
            while i < len(valores):
                if i > 0 and i < len(valores) - 1 and valores[i] in ['+', '-']:
                    operador = valores[i]
                    operando_izq = valores[i - 1]
                    operando_der = valores[i + 1]
                    
                    if operador == '+':
                        resultado = operando_izq + operando_der
                    else:  # '-'
                        resultado = operando_izq - operando_der
                    
                    print(f"    Paso: {operando_izq} {operador} {operando_der} = {resultado}")
                    # Reemplazar los 3 elementos con el resultado
                    valores = valores[:i-1] + [resultado] + valores[i+2:]
                    i = 0  # Reiniciar búsqueda
                else:
                    i += 1
            
            # Debe quedar un solo valor
            if len(valores) == 1:
                return valores[0]
            else:
                print(f"    ❌ Error: expresión mal formada, resultado: {valores}")
                return None
        
        except Exception as e:
            print(f"    ❌ Error evaluando expresión: {e}")
            return None
    
    def obtener_valor_operando(self, operando):
        """
        Obtiene el valor de un operando (número directo o variable con valor conocido)
        """
        if self.es_numero(operando):
            return float(operando)
        elif self.es_variable(operando) and operando in self.valores_variables:
            return self.valores_variables[operando]
        else:
            return None
    
    def evaluar_expresion(self, operando1, operador, operando2):
        """
        Evalúa una expresión aritmética simple
        """
        try:
            valor1 = self.obtener_valor_operando(operando1)
            valor2 = self.obtener_valor_operando(operando2)
            
            if valor1 is None or valor2 is None:
                return None
            
            if operador == "+":
                return valor1 + valor2
            elif operador == "-":
                return valor1 - valor2
            elif operador == "*":
                return valor1 * valor2
            elif operador == "/":
                if valor2 == 0:
                    print("Error: División por cero")
                    return None
                return valor1 / valor2
            else:
                print(f"Operador desconocido: {operador}")
                return None
        
        except Exception as e:
            print(f"Error evaluando expresión: {e}")
            return None
    
    def reconstruir_contenido(self):
        """Reconstruye el contenido del código con las optimizaciones aplicadas"""
        print("\n--- RECONSTRUYENDO CONTENIDO ---")
        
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
                    i += 1
                if i < len(self.tokens_optimizados):
                    contenido_reconstruido += ";\n"
            elif token == "MOSTRAR":
                # Manejar MOSTRAR
                contenido_reconstruido += "MOSTRAR "
                i += 1
                while i < len(self.tokens_optimizados) and self.tokens_optimizados[i] != ";":
                    contenido_reconstruido += self.tokens_optimizados[i]
                    if (i + 1 < len(self.tokens_optimizados) and 
                        self.tokens_optimizados[i + 1] != ";" and
                        self.tokens_optimizados[i] != "," and
                        self.tokens_optimizados[i + 1] != ","):
                        contenido_reconstruido += " "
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
            elif (self.es_variable(token) and 
                  i + 1 < len(self.tokens_optimizados) and 
                  self.tokens_optimizados[i + 1] == "="):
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
        print(f"Contenido optimizado:\n{self.contenido_optimizado}")
    
    def mostrar_resultados(self):
        """Muestra los resultados en una ventana"""
        ventana = tk.Toplevel()
        ventana.title("Optimización - Precálculo de Expresiones Constantes")
        ventana.geometry("1200x600")
        ventana.config(bg="#f0f8ff")
        
        # Frame principal
        main_frame = tk.Frame(ventana, bg="#f0f8ff")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        titulo = tk.Label(main_frame, text="🔢 OPTIMIZACIÓN: PRECÁLCULO DE EXPRESIONES CONSTANTES", 
                         font=("Arial", 16, "bold"), bg="#f0f8ff", fg="#2c3e50")
        titulo.pack(pady=(0, 20))
        
        # Información de la optimización
        info_text = f"Variables con valores conocidos: {len(self.valores_variables)}\nOptimizaciones aplicadas: {len(self.tokens) - len(self.tokens_optimizados)} tokens eliminados"
        info_label = tk.Label(main_frame, text=info_text, font=("Arial", 10), 
                             bg="#e8f4fd", relief="ridge", bd=2, padx=10, pady=5)
        info_label.pack(pady=(0, 20))
        
        # Frame para comparación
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
a = 2 + 3;
b = a;
c = b * 4 + 5;
d = c * 2 - 2;
e = d - 0;
f = e;
g = f + 0;
h = g * 3;
a = h;
MOSTRAR 'Resultado:', a;
ACABA"""

    # Tokens de ejemplo (simulados)
    tokens_ejemplo = [
        'INICIA', 'ENTERO', 'a', ',', 'b', ',', 'c', ',', 'd', ',', 'e', ',', 'f', ',', 'g', ',', 'h', ';',
        'a', '=', '2', '+', '3', ';',
        'b', '=', 'a', ';',
        'c', '=', 'b', '*', '4', '+', '5', ';',
        'd', '=', 'c', '*', '2', '-', '2', ';',
        'e', '=', 'd', '-', '0', ';',
        'f', '=', 'e', ';',
        'g', '=', 'f', '+', '0', ';',
        'h', '=', 'g', '*', '3', ';',
        'a', '=', 'h', ';',
        'MOSTRAR', "'Resultado:'", ',', 'a', ';',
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
        ('a', 'Identificador', 3), ('=', 'Operador', 3), ('2', 'Número', 3), ('+', 'Operador', 3), ('3', 'Número', 3), (';', 'Carácter', 3),
        ('b', 'Identificador', 4), ('=', 'Operador', 4), ('a', 'Identificador', 4), (';', 'Carácter', 4),
        ('c', 'Identificador', 5), ('=', 'Operador', 5), ('b', 'Identificador', 5), ('*', 'Operador', 5), ('4', 'Número', 5), ('+', 'Operador', 5), ('5', 'Número', 5), (';', 'Carácter', 5),
        ('d', 'Identificador', 6), ('=', 'Operador', 6), ('c', 'Identificador', 6), ('*', 'Operador', 6), ('2', 'Número', 6), ('-', 'Operador', 6), ('2', 'Número', 6), (';', 'Carácter', 6),
        ('e', 'Identificador', 7), ('=', 'Operador', 7), ('d', 'Identificador', 7), ('-', 'Operador', 7), ('0', 'Número', 7), (';', 'Carácter', 7),
        ('f', 'Identificador', 8), ('=', 'Operador', 8), ('e', 'Identificador', 8), (';', 'Carácter', 8),
        ('g', 'Identificador', 9), ('=', 'Operador', 9), ('f', 'Identificador', 9), ('+', 'Operador', 9), ('0', 'Número', 9), (';', 'Carácter', 9),
        ('h', 'Identificador', 10), ('=', 'Operador', 10), ('g', 'Identificador', 10), ('*', 'Operador', 10), ('3', 'Número', 10), (';', 'Carácter', 10),
        ('a', 'Identificador', 11), ('=', 'Operador', 11), ('h', 'Identificador', 11), (';', 'Carácter', 11),
        ('MOSTRAR', 'Palabra Reservada', 12), ("'Resultado:'", 'Cadena', 12), (',', 'Carácter', 12), ('a', 'Identificador', 12), (';', 'Carácter', 12),
        ('ACABA', 'Palabra Reservada', 13)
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
    optimizador = OptimizadorPrecalculoExpresiones(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()
