import tkinter as tk
from tkinter import ttk, scrolledtext
import re

class OptimizadorJunto:
    def __init__(self, contenido, tokens, tokens_tipo):
        self.contenido = contenido
        self.tokens = tokens.copy()
        self.tokens_tipo = tokens_tipo.copy()
        self.contenido_optimizado = ""
        self.valores_variables = {}
        self.oper_arit = []
        
        # Diccionario para guardar el código resultante de cada fase
        self.fases_codigo = {
            "nulas": "",
            "potencias": "",
            "constantes": "",
            "copias": ""
        }
        
        # Ejecutar el análisis y optimización
        # self.analizar(mostrar_ventana=False) # Lo llamamos desde fuera ahora

    def analizar(self, mostrar_ventana=True):
        max_iteraciones = 10
        iteracion = 0
        hubo_cambios = True

        while hubo_cambios and iteracion < max_iteraciones:
            tokens_antes = list(self.tokens)
            
            # 1. ELIMINACION DE SECUENCIAS NULAS
            self.ver_oper_arit()
            self.optimizar_secuencias_nulas()
            self.reconstruir_tokens_generico()
            self.reconstruir_contenido()
            # Solo guardamos la primera vez para ver el efecto aislado inicial
            if iteracion == 0:
                self.fases_codigo["nulas"] = self.contenido_optimizado
            
            # 2. REDUCCIÓN DE POTENCIAS
            self.ver_oper_arit()
            self.optimizar_reduccion_potencias()
            self.reconstruir_tokens_generico()
            self.reconstruir_contenido()
            if iteracion == 0:
                self.fases_codigo["potencias"] = self.contenido_optimizado

            # 3. PRECALCULAR EXP CONSTANTES
            self.optimizar_precalculo_constantes()
            self.reconstruir_contenido()
            if iteracion == 0:
                self.fases_codigo["constantes"] = self.contenido_optimizado

            # 4. PROPAGACIÓN DE COPIAS
            self.optimizar_propagacion_copias()
            self.reconstruir_contenido()
            # La última fase siempre muestra el estado actual acumulado
            self.fases_codigo["copias"] = self.contenido_optimizado

            if self.tokens == tokens_antes:
                hubo_cambios = False
            else:
                hubo_cambios = True
                print(f"--- Ciclo de optimización {iteracion + 1} completado ---")
            
            iteracion += 1

        # Final
        self.reconstruir_contenido()
        self.reconstruir_tokens_tipo()
        
        return self.contenido_optimizado

    # ==========================================
    # MÉTODOS AUXILIARES COMUNES
    # ==========================================

    def es_numero(self, token):
        try:
            float(token)
            return True
        except ValueError:
            return False

    def es_variable(self, token):
        operadores = ["+", "-", "*", "/", "=", ";", "INICIA", "ACABA", ",", '"', "'"]
        palabras_reservadas = ["ENTERO", "DECIMAL", "CARACTER", "CADENA", "BOOLEANO", "MOSTRAR", "GUARDAR"]
        return (token not in operadores and 
                token not in palabras_reservadas and 
                not self.es_numero(token) and
                not token.startswith('"') and
                not token.startswith("'"))

    def ver_oper_arit(self):
        """Extrae operaciones aritméticas de los tokens actuales"""
        self.oper_arit = []
        operadores = ["+", "-", "*", "/"]
        i = 0
        
        while i < len(self.tokens):
            # Buscar inicio de sentencia (después de ; o INICIA)
            if self.tokens[i] == ";" or self.tokens[i] == "INICIA":
                # Verificar si lo que sigue es una asignación con operación
                # Patrón: variable = ... ;
                
                # Buscar el siguiente ;
                j = i + 1
                temp_tokens = []
                tiene_operador = False
                
                while j < len(self.tokens) and self.tokens[j] != ";":
                    if self.tokens[j] in operadores:
                        tiene_operador = True
                    temp_tokens.append(self.tokens[j])
                    j += 1
                
                if j < len(self.tokens): # Encontró el ; de cierre
                    temp_tokens.append(";") # Agregar el ; al final
                    
                    # Si tiene operador y parece una asignación (var = ...)
                    if tiene_operador and len(temp_tokens) >= 3 and temp_tokens[1] == "=":
                        self.oper_arit.append(temp_tokens)
            i += 1
        
        print(f"Operaciones encontradas: {self.oper_arit}")

    def reconstruir_tokens_generico(self):
        """
        Reconstruye self.tokens reemplazando las operaciones originales 
        por las optimizadas en self.operaciones_optimizadas
        """
        if not hasattr(self, 'operaciones_optimizadas') or not self.operaciones_optimizadas:
            return

        tokens_nuevos = self.tokens.copy()
        
        # Iterar sobre las operaciones y sus versiones optimizadas
        # Asumimos que self.oper_arit y self.operaciones_optimizadas están alineados
        for i, operacion_original in enumerate(self.oper_arit):
            operacion_optimizada = self.operaciones_optimizadas[i]
            
            if operacion_original != operacion_optimizada:
                # Buscar la operación original en tokens_nuevos
                pos = self.encontrar_posicion_operacion(tokens_nuevos, operacion_original)
                if pos != -1:
                    # Reemplazar
                    tokens_nuevos[pos : pos + len(operacion_original)] = operacion_optimizada
                    print(f"  Reemplazo: {operacion_original} -> {operacion_optimizada}")
        
        self.tokens = tokens_nuevos
        self.operaciones_optimizadas = [] # Limpiar para la siguiente fase

    def encontrar_posicion_operacion(self, tokens_lista, operacion):
        if not operacion:
            return -1
        
        n = len(operacion)
        for i in range(len(tokens_lista) - n + 1):
            if tokens_lista[i : i + n] == operacion:
                return i
        return -1

    def reconstruir_contenido(self):
        """Reconstruye el contenido del código fuente con las optimizaciones"""
        # Estrategia simple: reconstruir desde tokens
        # Pero para mantener formato, intentamos respetar líneas si es posible.
        # Dado que hemos modificado tokens significativamente, reconstruir desde tokens es más seguro
        # para reflejar los cambios, aunque se pierda formato original exacto.
        
        contenido_reconstruido = ""
        indentacion = 0
        
        i = 0
        while i < len(self.tokens):
            token = self.tokens[i]
            
            if token == "INICIA":
                contenido_reconstruido += token + "\n"
                indentacion += 4
            elif token == "ACABA":
                indentacion -= 4
                contenido_reconstruido += token
            elif token == ";":
                contenido_reconstruido += token + "\n"
            elif token == ",":
                contenido_reconstruido += token + " "
            elif token.startswith("#"):
                contenido_reconstruido += token + "\n" + (" " * indentacion)
            elif token in ["ENTERO", "DECIMAL", "CARACTER", "CADENA", "BOOLEANO", "MOSTRAR", "GUARDAR"]:
                contenido_reconstruido += token + " "
            else:
                # Verificar si el siguiente es ; o , u operador para espaciado
                if i + 1 < len(self.tokens):
                    siguiente = self.tokens[i+1]
                    if siguiente in [";", ","]:
                        contenido_reconstruido += token
                    elif siguiente in ["=", "+", "-", "*", "/"]:
                        contenido_reconstruido += token + " "
                    elif token in ["=", "+", "-", "*", "/"]:
                        contenido_reconstruido += token + " "
                    else:
                        contenido_reconstruido += token + " "
                else:
                    contenido_reconstruido += token
            
            i += 1
            
        self.contenido_optimizado = contenido_reconstruido

    def reconstruir_tokens_tipo(self):
        """Reconstruye tokens_tipo para que coincida con self.tokens"""
        self.tokens_tipo = []
        # Esta es una reconstrucción simplificada, idealmente deberíamos preservar tipos
        # o re-analizar. Por ahora, asignamos tipos genéricos o intentamos inferir.
        linea_actual = 1 # Estimado
        
        for token in self.tokens:
            tipo = "Desconocido"
            if token in ["INICIA", "ACABA", "ENTERO", "DECIMAL", "MOSTRAR", "GUARDAR"]:
                tipo = "Palabra Reservada"
            elif token in [";", ",", "(", ")"]:
                tipo = "Carácter"
            elif token in ["+", "-", "*", "/", "="]:
                tipo = "Operador"
            elif self.es_numero(token):
                tipo = "Número"
            elif token.startswith('"') or token.startswith("'"):
                tipo = "Cadena"
            else:
                tipo = "Identificador"
            
            self.tokens_tipo.append((token, tipo, linea_actual))
            if token == ";":
                linea_actual += 1

    # ==========================================
    # 1. ELIMINACION DE SECUENCIAS NULAS
    # ==========================================
    
    def optimizar_secuencias_nulas(self):
        self.operaciones_optimizadas = []
        for operacion in self.oper_arit:
            operacion_optimizada = self.eliminar_secuencias_nulas_op(operacion)
            self.operaciones_optimizadas.append(operacion_optimizada)

    def eliminar_secuencias_nulas_op(self, operacion):
        if len(operacion) < 3:
            return operacion
        
        nueva_operacion = operacion.copy()
        cambios_realizados = True
        
        while cambios_realizados:
            cambios_realizados = False
            i = 0
            while i < len(nueva_operacion):
                # Multiplicación por 1: x * 1 -> x
                if (i > 0 and i < len(nueva_operacion) - 1 and 
                    nueva_operacion[i] == "*" and nueva_operacion[i+1] == "1"):
                    nueva_operacion.pop(i) # Elimina *
                    nueva_operacion.pop(i) # Elimina 1
                    cambios_realizados = True
                    continue
                
                # Multiplicación por 1: 1 * x -> x
                if (i > 0 and i < len(nueva_operacion) - 1 and 
                    nueva_operacion[i] == "*" and nueva_operacion[i-1] == "1"):
                    nueva_operacion.pop(i) # Elimina *
                    nueva_operacion.pop(i-1) # Elimina 1
                    i -= 1
                    cambios_realizados = True
                    continue

                # División por 1: x / 1 -> x
                if (i > 0 and i < len(nueva_operacion) - 1 and 
                    nueva_operacion[i] == "/" and nueva_operacion[i+1] == "1"):
                    nueva_operacion.pop(i) # Elimina /
                    nueva_operacion.pop(i) # Elimina 1
                    cambios_realizados = True
                    continue

                # Suma con 0: x + 0 -> x
                if (i > 0 and i < len(nueva_operacion) - 1 and 
                    nueva_operacion[i] == "+" and nueva_operacion[i+1] == "0"):
                    nueva_operacion.pop(i) # Elimina +
                    nueva_operacion.pop(i) # Elimina 0
                    cambios_realizados = True
                    continue

                # Suma con 0: 0 + x -> x
                if (i > 0 and i < len(nueva_operacion) - 1 and 
                    nueva_operacion[i] == "+" and nueva_operacion[i-1] == "0"):
                    nueva_operacion.pop(i) # Elimina +
                    nueva_operacion.pop(i-1) # Elimina 0
                    i -= 1
                    cambios_realizados = True
                    continue

                # Resta con 0: x - 0 -> x
                if (i > 0 and i < len(nueva_operacion) - 1 and 
                    nueva_operacion[i] == "-" and nueva_operacion[i+1] == "0"):
                    nueva_operacion.pop(i) # Elimina -
                    nueva_operacion.pop(i) # Elimina 0
                    cambios_realizados = True
                    continue
                
                i += 1
        
        return nueva_operacion

    # ==========================================
    # 2. REDUCCIÓN DE POTENCIAS
    # ==========================================

    def optimizar_reduccion_potencias(self):
        self.operaciones_optimizadas = []
        for operacion in self.oper_arit:
            operacion_optimizada = self.optimizar_multiplicacion(operacion)
            self.operaciones_optimizadas.append(operacion_optimizada)

    def optimizar_multiplicacion(self, operacion):
        # Solo optimizar si el patrón es exactamente: variable = variable * numero ;
        # [var, =, var, *, num, ;] -> len 6
        if len(operacion) == 6 and operacion[-1] == ";": 
            var_destino = operacion[0]
            igual = operacion[1]
            op1 = operacion[2]
            operador = operacion[3]
            op2 = operacion[4]
            
            if (igual == "=" and operador == "*" and 
                self.es_variable(op1) and self.es_numero(op2)):
                
                try:
                    multiplicador = float(op2)
                    # Solo optimizar para enteros positivos pequeños (ej: 2, 3)
                    # Si es 0 o 1, ya se encargó secuencias nulas o precalculo
                    if multiplicador.is_integer() and multiplicador > 1 and multiplicador <= 10:
                        n = int(multiplicador)
                        nueva_op = [var_destino, "="]
                        for k in range(n):
                            nueva_op.append(op1)
                            if k < n - 1:
                                nueva_op.append("+")
                        nueva_op.append(";")
                        print(f"  Potencia reducida: {operacion} -> {nueva_op}")
                        return nueva_op
                except ValueError:
                    pass
            
            # Caso inverso: var = num * var
            if (igual == "=" and operador == "*" and 
                self.es_numero(op1) and self.es_variable(op2)):
                try:
                    multiplicador = float(op1)
                    if multiplicador.is_integer() and multiplicador > 1 and multiplicador <= 10:
                        n = int(multiplicador)
                        nueva_op = [var_destino, "="]
                        for k in range(n):
                            nueva_op.append(op2)
                            if k < n - 1:
                                nueva_op.append("+")
                        nueva_op.append(";")
                        print(f"  Potencia reducida: {operacion} -> {nueva_op}")
                        return nueva_op
                except ValueError:
                    pass

        return operacion

    # ==========================================
    # 3. PRECALCULAR EXP CONSTANTES
    # ==========================================

    def optimizar_precalculo_constantes(self):
        self.rastrear_valores_variables()
        
        optimizaciones_realizadas = True
        pasada = 1
        
        while optimizaciones_realizadas:
            print(f"  --- Pasada Precalculo {pasada} ---")
            optimizaciones_realizadas = False
            i = 0
            while i < len(self.tokens) - 4:
                # Buscar patrón: variable = expresión ;
                if (i + 2 < len(self.tokens) and
                    self.es_variable(self.tokens[i]) and
                    self.tokens[i + 1] == "="):
                    
                    variable_destino = self.tokens[i]
                    fin_expresion = i + 2
                    while (fin_expresion < len(self.tokens) and self.tokens[fin_expresion] != ";"):
                        fin_expresion += 1
                    
                    if fin_expresion >= len(self.tokens):
                        i += 1
                        continue
                    
                    expresion = self.tokens[i + 2:fin_expresion]
                    
                    # Si es asignación simple o directa, actualizar valor y continuar
                    if len(expresion) == 1:
                        if self.es_numero(expresion[0]):
                            self.valores_variables[variable_destino] = float(expresion[0])
                        elif self.es_variable(expresion[0]) and expresion[0] in self.valores_variables:
                            self.valores_variables[variable_destino] = self.valores_variables[expresion[0]]
                        i += 1
                        continue
                    
                    # Verificar si tiene operadores
                    tiene_operador = any(token in ['+', '-', '*', '/'] for token in expresion)
                    if not tiene_operador:
                        i += 1
                        continue
                        
                    # Intentar precalcular
                    if self.puede_precalcular_expresion_completa(expresion):
                        valor_resultado = self.evaluar_expresion_con_jerarquia(expresion)
                        
                        if valor_resultado is not None:
                            print(f"  ✅ Precalculando: {' '.join(expresion)} = {valor_resultado}")
                            resultado_str = str(int(valor_resultado) if valor_resultado.is_integer() else valor_resultado)
                            
                            # Reemplazar en self.tokens
                            self.tokens[i + 2:fin_expresion] = [resultado_str]
                            
                            self.valores_variables[variable_destino] = valor_resultado
                            optimizaciones_realizadas = True
                            
                            # Ajustar índice
                            i = i + 3
                            continue
                i += 1
            pasada += 1

    def rastrear_valores_variables(self):
        self.valores_variables = {}
        i = 0
        while i < len(self.tokens) - 2:
            # variable = número ;
            if (i + 3 < len(self.tokens) and
                self.es_variable(self.tokens[i]) and
                self.tokens[i + 1] == "=" and
                self.es_numero(self.tokens[i + 2]) and
                self.tokens[i + 3] == ";"):
                self.valores_variables[self.tokens[i]] = float(self.tokens[i + 2])
            i += 1

    def puede_precalcular_expresion_completa(self, expresion):
        for token in expresion:
            if token in ["+", "-", "*", "/"]:
                continue
            if self.es_numero(token):
                continue
            if self.es_variable(token) and token in self.valores_variables:
                continue
            return False
        return True

    def evaluar_expresion_con_jerarquia(self, expresion):
        try:
            valores = []
            for token in expresion:
                if token in ['+', '-', '*', '/']:
                    valores.append(token)
                else:
                    valores.append(self.obtener_valor_operando(token))
            
            # Resolver * y /
            i = 0
            while i < len(valores):
                if i > 0 and i < len(valores) - 1 and valores[i] in ['*', '/']:
                    op = valores[i]
                    izq = valores[i-1]
                    der = valores[i+1]
                    res = izq * der if op == '*' else izq / der
                    valores = valores[:i-1] + [res] + valores[i+2:]
                    i = 0
                else:
                    i += 1
            
            # Resolver + y -
            i = 0
            while i < len(valores):
                if i > 0 and i < len(valores) - 1 and valores[i] in ['+', '-']:
                    op = valores[i]
                    izq = valores[i-1]
                    der = valores[i+1]
                    res = izq + der if op == '+' else izq - der
                    valores = valores[:i-1] + [res] + valores[i+2:]
                    i = 0
                else:
                    i += 1
            
            return valores[0] if len(valores) == 1 else None
        except:
            return None

    def obtener_valor_operando(self, operando):
        if self.es_numero(operando):
            return float(operando)
        if self.es_variable(operando) and operando in self.valores_variables:
            return self.valores_variables[operando]
        return 0 # Should not happen if checked before

    # ==========================================
    # 4. PROPAGACIÓN DE COPIAS
    # ==========================================

    def optimizar_propagacion_copias(self):
        cambios = True
        while cambios:
            cambios = False
            i = 0
            while i < len(self.tokens) - 3:
                # Buscar patrón: variable = variable ;
                if (self.es_variable(self.tokens[i]) and 
                    self.tokens[i+1] == "=" and 
                    self.es_variable(self.tokens[i+2]) and 
                    self.tokens[i+3] == ";"):
                    
                    var_destino = self.tokens[i]
                    var_origen = self.tokens[i+2]
                    pos_instruccion = i
                    
                    # Analizar si se puede propagar y eliminar
                    eliminar_instruccion, indices_reemplazo = self.analizar_propagacion(var_destino, var_origen, i + 4)
                    
                    if indices_reemplazo or eliminar_instruccion:
                        # Aplicar reemplazos
                        for idx in indices_reemplazo:
                            self.tokens[idx] = var_origen
                            print(f"  Propagado {var_destino} -> {var_origen} en índice {idx}")
                        
                        # Eliminar instrucción si corresponde
                        if eliminar_instruccion:
                            print(f"  Eliminando copia redundante: {var_destino} = {var_origen}")
                            del self.tokens[pos_instruccion:pos_instruccion+4]
                            cambios = True
                            break # Reiniciar escaneo para evitar problemas de índices
                        
                        if indices_reemplazo:
                            cambios = True
                
                i += 1

    def analizar_propagacion(self, destino, origen, inicio):
        indices_reemplazo = []
        se_puede_eliminar = True
        origen_modificado = False
        
        i = inicio
        while i < len(self.tokens):
            token = self.tokens[i]
            
            # Detectar si es escritura en origen
            es_escritura_origen = False
            if token == origen and i + 1 < len(self.tokens) and self.tokens[i+1] == "=":
                es_escritura_origen = True
            if i > 0 and self.tokens[i-1] == "GUARDAR" and token == origen:
                es_escritura_origen = True
                
            if es_escritura_origen:
                origen_modificado = True
            
            # Detectar si es escritura en destino
            es_escritura_destino = False
            if token == destino and i + 1 < len(self.tokens) and self.tokens[i+1] == "=":
                es_escritura_destino = True
            if i > 0 and self.tokens[i-1] == "GUARDAR" and token == destino:
                es_escritura_destino = True
            
            if es_escritura_destino:
                # Fin del alcance de la copia actual
                break
            
            # Detectar lectura de destino (si no es escritura)
            if token == destino and not es_escritura_destino:
                if origen_modificado:
                    # Si origen cambió, no podemos reemplazar destino por origen.
                    # Y como hay un uso de destino que depende del valor original,
                    # NO podemos eliminar la instrucción de copia.
                    se_puede_eliminar = False
                else:
                    # Podemos reemplazar
                    indices_reemplazo.append(i)
            
            i += 1
            
        return se_puede_eliminar, indices_reemplazo

    def obtener_codigo_optimizado(self):
        return self.contenido_optimizado
    
    def obtener_tokens_optimizados(self):
        return self.tokens
    
    def obtener_tokens_tipo_optimizados(self):
        return self.tokens_tipo

