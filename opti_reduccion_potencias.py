import tkinter as tk
from tkinter import ttk, scrolledtext
import re

class OptimizadorReduccionPotencias:
    def __init__(self, contenido, tokens, tokens_tipo):
        """
        Inicializa el optimizador de reducción de potencias
        Convierte multiplicaciones como var * 5 en var + var + var + var + var
        """
        self.contenido = contenido
        self.tokens = tokens.copy()  # Copia para no modificar el original
        self.tokens_tipo = tokens_tipo.copy()  # Copia para no modificar el original
        self.oper_arit = []
        self.operaciones_optimizadas = []
        self.tokens_optimizados = []
        self.tokens_tipo_optimizados = []
        self.contenido_optimizado = ""
        
        # Ejecutar el análisis y optimización
        self.analizar(mostrar_ventana=False)
    
    def analizar(self, mostrar_ventana=True):
        """Método principal que ejecuta todo el proceso de optimización"""
        print("=== INICIANDO OPTIMIZACIÓN POR REDUCCIÓN DE POTENCIAS ===")
        print(f"Tokens originales: {self.tokens}")
        
        self.ver_oper_arit()
        self.optimizar_operaciones()
        self.reconstruir_tokens()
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
        
        print(f"Operaciones aritméticas encontradas: {self.oper_arit}")
    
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
        # Una variable no es un operador ni un número
        operadores = ["+", "-", "*", "/", "=", ";", "INICIA", "ACABA"]
        return token not in operadores and not self.es_numero(token)
    
    def optimizar_operaciones(self):
        """Optimiza las operaciones encontrando multiplicaciones por números"""
        self.operaciones_optimizadas = []
        
        for operacion in self.oper_arit:
            operacion_optimizada = self.optimizar_multiplicacion(operacion)
            self.operaciones_optimizadas.append(operacion_optimizada)
        
        print(f"Operaciones optimizadas: {self.operaciones_optimizadas}")
    
    def optimizar_multiplicacion(self, operacion):
        """
        Optimiza una operación específica buscando patrones var * numero
        Convierte: var * 5 -> var + var + var + var + var
        SOLO si la multiplicación es la ÚNICA operación (sin otras sumas/restas)
        """
        if len(operacion) < 3:
            return operacion
        
        # REGLA: Solo optimizar si el patrón es exactamente: variable = variable * numero
        # Es decir, la operación debe tener EXACTAMENTE 3 elementos después del =
        # Formato: [variable, =, variable, *, numero]
        
        # Verificar que sea una asignación simple: var = var * num
        if len(operacion) == 5:  # Exactamente 5 tokens: var = var * num
            if (operacion[1] == "=" and
                operacion[3] == "*" and
                self.es_variable(operacion[0]) and
                self.es_variable(operacion[2]) and
                self.es_numero(operacion[4])):
                
                variable_destino = operacion[0]
                variable_origen = operacion[2]
                numero = int(operacion[4])
                
                # Solo optimizar si el número está entre 2 y 10 (para evitar código muy largo)
                if 2 <= numero <= 10:
                    print(f"Optimizando: {variable_destino} = {variable_origen} * {numero}")
                    
                    # Crear la suma: var + var + var...
                    suma_optimizada = []
                    for j in range(numero):
                        suma_optimizada.append(variable_origen)
                        if j < numero - 1:  # No agregar + al final
                            suma_optimizada.append("+")
                    
                    # Construir nueva operación: var = var + var + var...
                    nueva_operacion = [variable_destino, "="] + suma_optimizada
                    
                    print(f"Resultado optimizado: {' '.join(nueva_operacion)}")
                    return nueva_operacion
        
        # Si no cumple el patrón exacto, NO optimizar
        return operacion
    
    def reconstruir_tokens(self):
        """Reconstruye la lista de tokens con las optimizaciones aplicadas"""
        self.tokens_optimizados = self.tokens.copy()
        
        # Para cada operación optimizada, reemplazar en tokens_optimizados
        idx_operacion = 0
        for i, operacion_original in enumerate(self.oper_arit):
            if idx_operacion < len(self.operaciones_optimizadas):
                operacion_optimizada = self.operaciones_optimizadas[idx_operacion]
                
                if operacion_original != operacion_optimizada:
                    # Encontrar la posición de la operación original en tokens
                    pos_inicio = self.encontrar_posicion_operacion(operacion_original)
                    if pos_inicio != -1:
                        # Reemplazar tokens
                        pos_fin = pos_inicio + len(operacion_original)
                        self.tokens_optimizados = (self.tokens_optimizados[:pos_inicio] + 
                                                 operacion_optimizada + 
                                                 self.tokens_optimizados[pos_fin:])
                
                idx_operacion += 1
        
        print(f"Tokens optimizados: {self.tokens_optimizados}")
    
    def encontrar_posicion_operacion(self, operacion):
        """Encuentra la posición de una operación en la lista de tokens"""
        if not operacion:
            return -1
            
        for i in range(len(self.tokens) - len(operacion) + 1):
            if self.tokens[i:i + len(operacion)] == operacion:
                return i
        return -1
    
    def reconstruir_tokens_tipo(self):
        """Reconstruye tokens_tipo para que coincida con tokens_optimizados"""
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
    
    def reconstruir_contenido(self):
        """Reconstruye el contenido del código fuente con las optimizaciones"""
        # Reconstruir línea por línea manteniendo la estructura
        lineas = self.contenido.split('\n')
        lineas_optimizadas = []
        
        for linea in lineas:
            linea_optimizada = linea
            
            # Buscar multiplicaciones en la línea
            for operacion_original, operacion_optimizada in zip(self.oper_arit, self.operaciones_optimizadas):
                if operacion_original != operacion_optimizada:
                    # Convertir operaciones a string para búsqueda
                    patron_original = ' '.join(operacion_original)
                    patron_optimizado = ' '.join(operacion_optimizada)
                    
                    if patron_original in linea_optimizada:
                        linea_optimizada = linea_optimizada.replace(patron_original, patron_optimizado)
            
            lineas_optimizadas.append(linea_optimizada)
        
        self.contenido_optimizado = '\n'.join(lineas_optimizadas)
        print(f"Contenido optimizado:\n{self.contenido_optimizado}")
    
    def mostrar_resultados(self):
        """Muestra los resultados en una ventana"""
        ventana = tk.Toplevel()
        ventana.title("Optimización -- Reducción de Potencias")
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
        self.reconstruir_tokens_tipo()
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
    optimizador = OptimizadorReduccionPotencias(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()
