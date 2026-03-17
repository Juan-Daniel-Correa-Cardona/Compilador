import tkinter as tk
from tkinter import ttk
import re
import networkx as nx
import matplotlib.pyplot as plt
from datetime import datetime

class Semantico:
    def __init__(self,tokens_tipo, tokens, contenido):
        self.contenido = contenido
        self.tokens_tipo = tokens_tipo
        self.tokens = tokens
        self.varENTERAS = []
        self.varDECIMALES = []
        self.varCARACTERES = []
        self.varCADENAS = []
        self.varBOOLEANAS = []
        #self.analizar()

    def analizar(self):
        self.a = False
        self.hay_errores = False
        self.errores_encontrados = [] 
        
        self.ver_cual_es_var()
        self.llen_arr_var_declaradas()
        self.no_repetir()
        self.ver_oper_arit()
        self.renglon_separa()
        self.variables_no_declaradas()
        self.detectar_variables_con_entrada()  # Nuevo método para MOSTRAR-GUARDAR
        self.sacar_valor_variable()
        self.analizar_operaciones()

        
        if self.llama == True:
            self.hay_errores = True
            for var in self.repetidas:
                error_msg = f"Error: La variable {var} está declarada más de una vez."
                self.errores_encontrados.append(error_msg)

        if len(self.no_declaradas) > 0:
            self.hay_errores = True
            error_msg = "Error: Las siguientes variables se usan y no están declaradas:"
            self.errores_encontrados.append(error_msg)
            for var in self.no_declaradas:
                sub_error = f" - {var}"
                self.errores_encontrados.append(sub_error)
        
        if self.oper_validas == False:
            self.hay_errores = True
            for oper in self.oper_arit:
                if oper not in self.oper_arit_validas:
                    error_msg = f"Error: La operación aritmética {' '.join(oper)} contiene variables no declaradas, sin valor o valores incompatibles."
                    self.errores_encontrados.append(error_msg)

        if self.validas_variables == True:
            pass
        else:
            self.hay_errores = True
            error_msg = "Hay variables que tienen valor asignado incorrecto"
            self.errores_encontrados.append(error_msg)

        
        if self.hay_errores:
            self.mostrar_ventana_errores()
        
        if self.hay_errores == False and len(self.oper_arit_validas) > 0:
            self.realizar_operaciones_aritmeticas_validas()
            
           
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            for i, proceso in enumerate(self.procesos_arbol):
                nombre_archivo = f"arbol_semantico_{proceso['variable']}_{timestamp}.pdf"
                self.generar_arbol_individual_pdf(proceso, nombre_archivo)
            
           
            self.tabla_gramatical_semantica()
            return self.hay_errores
                
        elif len(self.oper_arit_validas) == 0:
            pass
    
    def enviar_errores(self):
        return self.errores_encontrados

    def realizar_operaciones_aritmeticas_validas(self):
        """
        Realiza las operaciones aritméticas válidas siguiendo la jerarquía de operadores
        y genera el proceso para el árbol semántico.
        """
        self.procesos_arbol = []
        
        for operacion in self.oper_arit_validas:
            if len(operacion) >= 3: 
                variable = operacion[0]
                expresion = operacion[2:]  
                
                
                arbol_nodos = []
                resultado = self.construir_arbol_jerarquia_correcta(expresion, arbol_nodos)
                
               
                self.actualizar_valor_variable(variable, resultado)
                
                self.procesos_arbol.append({
                    'variable': variable,
                    'expresion': ' '.join(expresion),
                    'resultado': resultado,
                    'arbol_nodos': arbol_nodos
                })
        
        return self.procesos_arbol
    
    def actualizar_valor_variable(self, variable, nuevo_valor):
        """
        Actualiza el valor de una variable después de una operación para usar en operaciones posteriores
        """
        
        for i, var_info in enumerate(self.vari_valor):
            if var_info[0] == variable:
              
                if var_info[2] == "ENTERO":
                    self.vari_valor[i] = (variable, str(int(nuevo_valor)), "ENTERO")
                elif var_info[2] == "DECIMAL":
                    self.vari_valor[i] = (variable, str(float(nuevo_valor)), "DECIMAL")
                return
        
       
        if variable in self.varENTERAS:
            self.vari_valor.append((variable, str(int(nuevo_valor)), "ENTERO"))
        elif variable in self.varDECIMALES:
            self.vari_valor.append((variable, str(float(nuevo_valor)), "DECIMAL"))
    
    def construir_arbol_jerarquia_correcta(self, tokens, arbol_nodos):
        """
        Construye el árbol respetando CORRECTAMENTE la jerarquía de operadores
        Para n1 + n2 * 2 + 1:
        1. Primero n2 * 2 = temp1
        2. Luego n1 + temp1 = temp2  
        3. Finalmente temp2 + 1 = resultado
        """
        if len(tokens) == 1:
           
            return self.crear_nodo_operando(tokens[0], arbol_nodos)
        
        
        operandos = []
        operadores = []
        
        for i in range(len(tokens)):
            if i % 2 == 0: 
                operandos.append(tokens[i])
            else:  
                operadores.append(tokens[i])
        
       
        i = 0
        while i < len(operadores):
            if operadores[i] in ['*', '/']:
              
                operando_izq = operandos[i]
                operador = operadores[i]
                operando_der = operandos[i + 1]
                
              
                resultado_nodo = self.crear_subarbol_operacion(
                    operando_izq, operador, operando_der, arbol_nodos
                )
                
                
                operandos[i] = resultado_nodo
                operandos.pop(i + 1)
                operadores.pop(i)
               
            else:
                i += 1
        
        
        while len(operadores) > 0:
          
            operando_izq = operandos[0]
            operador = operadores[0]
            operando_der = operandos[1]
            
            
            resultado_nodo = self.crear_subarbol_operacion(
                operando_izq, operador, operando_der, arbol_nodos
            )
            
          
            operandos[0] = resultado_nodo
            operandos.pop(1)
            operadores.pop(0)
        
       
        return operandos[0]['valor'] if isinstance(operandos[0], dict) else operandos[0]
    
    def crear_subarbol_operacion(self, operando_izq, operador, operando_der, arbol_nodos):
        """
        Crea un subárbol para una operación específica (operando1 operador operando2)
        """
        # Procesar operando izquierdo
        if isinstance(operando_izq, dict):
            nodo_izq = operando_izq  # Ya es un nodo
            valor_izq = operando_izq['valor']
        else:
            valor_izq = self.crear_nodo_operando(operando_izq, arbol_nodos)
            nodo_izq = arbol_nodos[-1]  # El último nodo creado
        
        # Procesar operando derecho
        if isinstance(operando_der, dict):
            nodo_der = operando_der  # Ya es un nodo
            valor_der = operando_der['valor']
        else:
            valor_der = self.crear_nodo_operando(operando_der, arbol_nodos)
            nodo_der = arbol_nodos[-1]  # El último nodo creado
        
        # Crear nodo del operador
        nodo_operador = {
            'id': f'sig_{len(arbol_nodos)}',
            'label': 'sig',
            'valor': operador,
            'tipo': 'operador',
            'hijos': []
        }
        arbol_nodos.append(nodo_operador)
        
        # Calcular resultado
        if operador == '+':
            resultado = valor_izq + valor_der
        elif operador == '-':
            resultado = valor_izq - valor_der
        elif operador == '*':
            resultado = valor_izq * valor_der
        elif operador == '/':
            resultado = valor_izq / valor_der if valor_der != 0 else 0
        
        # Crear nodo Expresion que representa el resultado de la operación
        nodo_expresion = {
            'id': f'expr_{len(arbol_nodos)}',
            'label': 'Expresion',
            'valor': resultado,
            'tipo': 'expresion',
            'hijos': [nodo_izq['id'], nodo_operador['id'], nodo_der['id']]
        }
        arbol_nodos.append(nodo_expresion)
        
        return nodo_expresion
    
    def crear_nodo_operando(self, token, arbol_nodos):
        """
        Crea nodos para un operando (variable, número, etc.)
        """
        if self.entero1(token):
            valor = int(token)
            # Crear nodo Entero
            nodo_entero = {
                'id': f'entero_{len(arbol_nodos)}',
                'label': 'Entero',
                'valor': valor,
                'tipo': 'literal',
                'hijos': []
            }
            arbol_nodos.append(nodo_entero)
            
            # Crear nodo Oper -> Entero
            nodo_oper = {
                'id': f'oper_{len(arbol_nodos)}',
                'label': 'Oper',
                'valor': valor,
                'tipo': 'operando',
                'hijos': [nodo_entero['id']]
            }
            arbol_nodos.append(nodo_oper)
            return valor
            
        elif self.decimal1(token):
            valor = float(token)
            # Crear nodo Decimal
            nodo_decimal = {
                'id': f'decimal_{len(arbol_nodos)}',
                'label': 'Decimal',
                'valor': valor,
                'tipo': 'literal',
                'hijos': []
            }
            arbol_nodos.append(nodo_decimal)
            
            # Crear nodo Oper -> Decimal
            nodo_oper = {
                'id': f'oper_{len(arbol_nodos)}',
                'label': 'Oper',
                'valor': valor,
                'tipo': 'operando',
                'hijos': [nodo_decimal['id']]
            }
            arbol_nodos.append(nodo_oper)
            return valor
            
        elif token in self.variablesss:
            # Buscar valor de la variable
            valor = 0
            variable_encontrada = False
            
            # Función auxiliar para resolver referencias a otras variables
            def resolver_valor_real(nombre_var, visitados=None):
                if visitados is None:
                    visitados = set()
                
                if nombre_var in visitados:
                    return 0 # Evitar ciclos
                visitados.add(nombre_var)
                
                for v_info in self.vari_valor:
                    if v_info[0] == nombre_var:
                        val = v_info[1]
                        if val == "operacion":
                            return 0
                        # Si el valor es otra variable, resolver recursivamente
                        if val in self.variablesss:
                            return resolver_valor_real(val, visitados)
                        return val
                return 0

            for var_info in self.vari_valor:
                if var_info[0] == token:
                    variable_encontrada = True
                    
                    # Obtener el valor real resolviendo referencias
                    valor_real = var_info[1]
                    if valor_real in self.variablesss:
                        valor_real = resolver_valor_real(valor_real)
                    
                    if var_info[2] == "ENTERO":
                        # Si es "operacion", significa que es resultado de una operación anterior
                        if valor_real == "operacion":
                            valor = 0  # Este caso se manejará con valores actualizados
                        else:
                            try:
                                valor = int(valor_real)
                            except ValueError:
                                valor = 0
                    elif var_info[2] == "DECIMAL":
                        if valor_real == "operacion":
                            valor = 0.0  # Este caso se manejará con valores actualizados
                        else:
                            try:
                                valor = float(valor_real)
                            except ValueError:
                                valor = 0.0
                    break
            
            # Si la variable está declarada pero no tiene valor asignado, es un error
            if not variable_encontrada:
                # Verificar si está declarada pero sin valor
                if (token in self.varENTERAS or token in self.varDECIMALES or 
                    token in self.varCARACTERES or token in self.varCADENAS or 
                    token in self.varBOOLEANAS):
                    error_msg = f"Error: La variable '{token}' está declarada pero no tiene valor asignado y se usa en una operación."
                    self.errores_encontrados.append(error_msg)
                    self.hay_errores = True
            
            # Crear nodo nomVar
            nodo_nomvar = {
                'id': f'nomvar_{len(arbol_nodos)}',
                'label': 'nomVar',
                'valor': valor,
                'tipo': 'variable',
                'hijos': []
            }
            arbol_nodos.append(nodo_nomvar)
            
            # Crear nodo Oper -> nomVar
            nodo_oper = {
                'id': f'oper_{len(arbol_nodos)}',
                'label': 'Oper',
                'valor': valor,
                'tipo': 'operando',
                'hijos': [nodo_nomvar['id']]
            }
            arbol_nodos.append(nodo_oper)
            return valor
        
        return 0
    
    def procesar_operando(self, token, nodos):
        """
        Procesa un operando y crea los nodos correspondientes
        """
        if self.entero1(token):
            valor = int(token)
            # Entero
            nodos.append({
                'id': f'entero_{len(nodos)}',
                'label': 'Entero',
                'valor': valor,
                'hijos': []
            })
            entero_id = f'entero_{len(nodos)-1}'
            
            # Oper -> Entero
            nodos.append({
                'id': f'oper_{len(nodos)}',
                'label': 'Oper',
                'valor': valor,
                'hijos': [entero_id]
            })
            return valor
            
        elif self.decimal1(token):
            valor = float(token)
            # Decimal
            nodos.append({
                'id': f'decimal_{len(nodos)}',
                'label': 'Decimal',
                'valor': valor,
                'hijos': []
            })
            decimal_id = f'decimal_{len(nodos)-1}'
            
            # Oper -> Decimal
            nodos.append({
                'id': f'oper_{len(nodos)}',
                'label': 'Oper',
                'valor': valor,
                'hijos': [decimal_id]
            })
            return valor
            
        elif token in self.variablesss:
            # Buscar valor de la variable
            valor = 0
            for var_info in self.vari_valor:
                if var_info[0] == token:
                    if var_info[2] == "ENTERO":
                        valor = int(var_info[1]) if var_info[1] != "operacion" else 0
                    elif var_info[2] == "DECIMAL":
                        valor = float(var_info[1]) if var_info[1] != "operacion" else 0.0
                    break
            
            # nomVar
            nodos.append({
                'id': f'nomvar_{len(nodos)}',
                'label': 'nomVar',
                'valor': valor,
                'hijos': []
            })
            nomvar_id = f'nomvar_{len(nodos)-1}'
            
            # Oper -> nomVar
            nodos.append({
                'id': f'oper_{len(nodos)}',
                'label': 'Oper',
                'valor': valor,
                'hijos': [nomvar_id]
            })
            return valor
            
        elif token == "VERDADERO":
            # Verdadero
            nodos.append({
                'id': f'verdadero_{len(nodos)}',
                'label': 'Verdadero',
                'valor': True,
                'hijos': []
            })
            verdadero_id = f'verdadero_{len(nodos)-1}'
            
            # Oper -> Verdadero
            nodos.append({
                'id': f'oper_{len(nodos)}',
                'label': 'Oper',
                'valor': 1,
                'hijos': [verdadero_id]
            })
            return 1
            
        elif token == "FALSO":
            # Falso
            nodos.append({
                'id': f'falso_{len(nodos)}',
                'label': 'Falso',
                'valor': False,
                'hijos': []
            })
            falso_id = f'falso_{len(nodos)-1}'
            
            # Oper -> Falso
            nodos.append({
                'id': f'oper_{len(nodos)}',
                'label': 'Oper',
                'valor': 0,
                'hijos': [falso_id]
            })
            return 0
        
        return 0

    def generar_arbol_pdf(self, nombre_archivo="arbol_semantico.pdf"):
        """
        Genera el árbol semántico en formato PDF usando networkx y matplotlib
        """
        if not hasattr(self, 'procesos_arbol') or not self.procesos_arbol:
            return
        
        try:
            # Crear figura en orientación horizontal (landscape)
            fig, axes = plt.subplots(1, len(self.procesos_arbol), figsize=(14*len(self.procesos_arbol), 10))
            if len(self.procesos_arbol) == 1:
                axes = [axes]
            
            fig.suptitle('Árbol Semántico', fontsize=18, fontweight='bold')
            
            for i, proceso in enumerate(self.procesos_arbol):
                ax = axes[i] if len(self.procesos_arbol) > 1 else axes[0]
                
                # Crear grafo dirigido
                G = nx.DiGraph()
                
                # Agregar nodos
                for nodo in proceso['arbol_nodos']:
                    label = f"{nodo['label']}\nvalor {nodo['valor']}"
                    G.add_node(nodo['id'], label=label, nodo_data=nodo)
                
                # Agregar aristas
                for nodo in proceso['arbol_nodos']:
                    for hijo_id in nodo['hijos']:
                        G.add_edge(nodo['id'], hijo_id)
                
                # Encontrar nodo raíz (el último nodo Expresion creado)
                raiz = None
                for nodo in reversed(proceso['arbol_nodos']):
                    if nodo['label'] == 'Expresion':
                        raiz = nodo['id']
                        break
                
                if not raiz and proceso['arbol_nodos']:
                    # Si no hay Expresion, tomar el último nodo
                    raiz = proceso['arbol_nodos'][-1]['id']
                
                if raiz:
                    # Crear layout jerárquico con más espaciado horizontal
                    pos = self.crear_layout_jerarquico(G, raiz)
                    
                    # Dibujar nodos
                    labels = nx.get_node_attributes(G, 'label')
                    
                    # Dibujar aristas
                    nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowsize=20, 
                                         edge_color='black', arrowstyle='->', width=2)
                    
                    # Dibujar nodos como rectángulos
                    for nodo_id, (x, y) in pos.items():
                        # Dibujar rectángulo
                        rect = plt.Rectangle((x-0.5, y-0.25), 1.0, 0.5, 
                                           facecolor='lightblue', edgecolor='black', linewidth=2)
                        ax.add_patch(rect)
                        
                        # Agregar texto
                        ax.text(x, y, labels[nodo_id], ha='center', va='center', 
                               fontsize=10, fontweight='bold')
                    
                    ax.set_title(f"{proceso['variable']} = {proceso['expresion']}", 
                               fontsize=14, fontweight='bold', pad=20)
                
                ax.set_aspect('equal')
                ax.axis('off')
            
            # Guardar como PDF en orientación horizontal
            plt.tight_layout()
            plt.savefig(nombre_archivo, format='pdf', bbox_inches='tight', dpi=300, 
                       orientation='landscape')  # ← Aquí está el cambio clave
            plt.close()
            
        except Exception as e:
            import traceback
            traceback.print_exc()
    
    def crear_layout_jerarquico(self, G, raiz):
        """
        Crea un layout jerárquico para el árbol con mejor espaciado horizontal
        """
        pos = {}
        
        # Calcular niveles
        niveles = {}
        self.calcular_niveles(G, raiz, 0, niveles)
        
        # Agrupar nodos por nivel
        nodos_por_nivel = {}
        for nodo, nivel in niveles.items():
            if nivel not in nodos_por_nivel:
                nodos_por_nivel[nivel] = []
            nodos_por_nivel[nivel].append(nodo)
        
        # Posicionar nodos con mejor espaciado horizontal
        for nivel, nodos in nodos_por_nivel.items():
            y = -nivel * 2.0  # Mayor separación vertical
            
            if len(nodos) == 1:
                x = 0
                pos[nodos[0]] = (x, y)
            else:
                # Distribuir horizontalmente con más espacio
                ancho_total = (len(nodos) - 1) * 3.0  # Más separación horizontal
                x_inicio = -ancho_total / 2
                
                for i, nodo in enumerate(nodos):
                    x = x_inicio + i * 3.0
                    pos[nodo] = (x, y)
        
        return pos
    
    def calcular_niveles(self, G, nodo, nivel, niveles):
        """
        Calcula el nivel de cada nodo en el árbol
        """
        niveles[nodo] = nivel
        
        for hijo in G.successors(nodo):
            self.calcular_niveles(G, hijo, nivel + 1, niveles)
        
    def generar_arbol_individual_pdf(self, proceso, nombre_archivo):
        """
        Genera un PDF para una sola operación aritmética
        """
        try:
            # Crear figura para una sola operación
            fig, ax = plt.subplots(1, 1, figsize=(12, 10))
            
            fig.suptitle('Árbol Semántico', fontsize=18, fontweight='bold')
            
            # Crear grafo dirigido
            G = nx.DiGraph()
            
            # Agregar nodos
            for nodo in proceso['arbol_nodos']:
                label = f"{nodo['label']}\nvalor {nodo['valor']}"
                G.add_node(nodo['id'], label=label, nodo_data=nodo)
            
            # Agregar aristas
            for nodo in proceso['arbol_nodos']:
                for hijo_id in nodo['hijos']:
                    G.add_edge(nodo['id'], hijo_id)
            
            # Encontrar nodo raíz (el último nodo Expresion creado)
            raiz = None
            for nodo in reversed(proceso['arbol_nodos']):
                if nodo['label'] == 'Expresion':
                    raiz = nodo['id']
                    break
            
            if not raiz and proceso['arbol_nodos']:
                # Si no hay Expresion, tomar el último nodo
                raiz = proceso['arbol_nodos'][-1]['id']
            
            if raiz:
                # Crear layout jerárquico con más espaciado horizontal
                pos = self.crear_layout_jerarquico(G, raiz)
                
                # Dibujar nodos
                labels = nx.get_node_attributes(G, 'label')
                
                # Dibujar aristas
                nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowsize=25, 
                                     edge_color='black', arrowstyle='->', width=2.5)
                
                # Dibujar nodos como rectángulos
                for nodo_id, (x, y) in pos.items():
                    # Dibujar rectángulo más grande para una sola operación
                    rect = plt.Rectangle((x-0.6, y-0.3), 1.2, 0.6, 
                                       facecolor='lightblue', edgecolor='black', linewidth=2)
                    ax.add_patch(rect)
                    
                    # Agregar texto más grande
                    ax.text(x, y, labels[nodo_id], ha='center', va='center', 
                           fontsize=12, fontweight='bold')
                
                ax.set_title(f"{proceso['variable']} = {proceso['expresion']}", 
                           fontsize=16, fontweight='bold', pad=25)
            
            ax.set_aspect('equal')
            ax.axis('off')
            
            # Guardar como PDF en orientación horizontal
            plt.tight_layout()
            plt.savefig(nombre_archivo, format='pdf', bbox_inches='tight', dpi=300, 
                       orientation='landscape')
            plt.close()
            
        except Exception as e:
            import traceback
            traceback.print_exc()

    def analizar_operaciones(self):
        self.oper_arit_validas = []
        self.oper_validas = True
        self.oper_arit_no_validas = []
        for operacion in self.oper_arit:
            valido = True
            for i in range(len(operacion)):
                if i == 0:
                    if operacion[i] in self.varENTERAS or operacion[i] in self.varDECIMALES:
                        pass
                    else:
                        valido = False
                elif i > 1:
                    if i % 2 == 0:
                        if operacion[i] in self.varENTERAS or operacion[i] in self.varDECIMALES:
                            # Verificar que la variable tenga valor asignado
                            variable_tiene_valor = False
                            for var_info in self.vari_valor:
                                if var_info[0] == operacion[i]:
                                    variable_tiene_valor = True
                                    break
                            
                            # Verificar si es una variable con entrada (MOSTRAR-GUARDAR)
                            es_variable_con_entrada = operacion[i] in getattr(self, 'variables_con_entrada', [])
                            
                            if not variable_tiene_valor and not es_variable_con_entrada:
                                # Verificar si está declarada pero sin valor
                                if (operacion[i] in self.varENTERAS or operacion[i] in self.varDECIMALES):
                                    error_msg = f"Error: La variable '{operacion[i]}' está declarada pero no tiene valor asignado y se usa en operación aritmética."
                                    self.errores_encontrados.append(error_msg)
                                    self.hay_errores = True
                                    valido = False
                        elif self.entero1(operacion[i]) != False or self.decimal1(operacion[i]) != False:
                            pass
                        else:
                            valido = False
            if valido:
                self.oper_arit_validas.append(operacion)
                if operacion[0] in self.varENTERAS:
                    self.vari_valor.append((operacion[0], "operacion", "ENTERO"))
                elif operacion[0] in self.varDECIMALES:
                    self.vari_valor.append((operacion[0], "operacion", "DECIMAL"))
            else:
                self.oper_arit_no_validas.append(operacion)
                self.oper_validas = False
        
    def validar_valor_variables(self):
        self.validas_variables = False
        for var in self.vari_valor:
            var1, var2, var3 = var
            if var1 in self.varENTERAS or var1 in self.varDECIMALES or var1 in self.varCARACTERES or var1 in self.varCADENAS or var1 in self.varBOOLEANAS:
                if var3 == "ENTERO" and var1 in self.varENTERAS:
                   self.validas_variables = True
                elif var3 == "DECIMAL" and var1 in self.varDECIMALES:
                   self.validas_variables = True
                elif var3 == "BOOLEANO" and var1 in self.varBOOLEANAS:
                   self.validas_variables = True
                elif var3 == "CARACTER" and var1 in self.varCARACTERES:
                   self.validas_variables = True
                elif var3 == "CADENA" and var1 in self.varCADENAS:
                   self.validas_variables = True

    def detectar_variables_con_entrada(self):
        """
        Detecta el patrón MOSTRAR seguido de GUARDAR variable
        y asigna valores por defecto a esas variables para que no marquen error
        """
        self.variables_con_entrada = []
        
        for i in range(len(self.renglones) - 1):
            renglon_actual = self.renglones[i]
            renglon_siguiente = self.renglones[i + 1]
            
            # Verificar si el renglón actual tiene MOSTRAR
            if "MOSTRAR" in renglon_actual:
                # Verificar si el siguiente renglón tiene GUARDAR
                if len(renglon_siguiente) >= 3 and renglon_siguiente[1] == "GUARDAR":
                    # La variable está en la posición 2 del renglón (después de GUARDAR)
                    variable = renglon_siguiente[2]
                    
                    # Verificar que la variable esté declarada
                    if variable in self.variablesss:
                        if variable not in self.variables_con_entrada:
                            self.variables_con_entrada.append(variable)
    
    def sacar_valor_variable(self):
        self.vari_valor = []
        self.contando = 0
        self.validas_variables = True
        
        # Primero, asignar valores por defecto a variables con entrada (MOSTRAR-GUARDAR)
        for variable in self.variables_con_entrada:
            if variable in self.varENTERAS:
                self.vari_valor.append((variable, "0", "ENTERO"))
            elif variable in self.varDECIMALES:
                self.vari_valor.append((variable, "0.0", "DECIMAL"))
            elif variable in self.varCARACTERES:
                self.vari_valor.append((variable, '"a"', "CARACTER"))
            elif variable in self.varCADENAS:
                self.vari_valor.append((variable, '""', "CADENA"))
            elif variable in self.varBOOLEANAS:
                self.vari_valor.append((variable, "FALSO", "BOOLEANO"))
        for renglon in self.renglones:
            for i in range(len(renglon)):
                if renglon[i] == "=":
                    # Verificar diferentes tipos de asignación
                    tiene_punto_coma_despues = False
                    valor_asignado = None
                    
                    # Caso 1: variable = valor;
                    if i+2 < len(renglon) and renglon[i+2] == ";":
                        tiene_punto_coma_despues = True
                        valor_asignado = renglon[i+1]
                    # Caso 2: variable = "valor";  (cadenas con comillas)
                    elif i+1 < len(renglon) and (renglon[i+1].startswith('"') or 
                         (i+3 < len(renglon) and renglon[i+3] == ";")):
                        tiene_punto_coma_despues = True
                        valor_asignado = renglon[i+1]
                        
                        # Si el valor no tiene comillas pero parece ser una cadena/caracter, agregárselas
                        if not valor_asignado.startswith('"') and not self.entero1(valor_asignado) and not self.decimal1(valor_asignado) and valor_asignado not in ["VERDADERO", "FALSO"] and valor_asignado not in self.variablesss:
                            # Buscar si hay comillas separadas en tokens adyacentes
                            if i+1 < len(renglon) and renglon[i+1] == '"':
                                # Caso: variable = " contenido ";
                                if i+3 < len(renglon) and renglon[i+3] == '"':
                                    valor_asignado = f'"{renglon[i+2]}"'
                        
                    if tiene_punto_coma_despues and renglon[i-1] in self.variablesss:
                        self.contando += 1
                        variable = renglon[i-1]
                        
                        aux = self.valor_de_variable(valor_asignado, renglon[0], variable)
                        
                        if aux == "ENTERO" or aux == "DECIMAL" or aux == "BOOLEANO" or aux == "CARACTER" or aux == "CADENA":
                            # Verificar compatibilidad de tipos
                            if self.validar_compatibilidad_tipos(variable, aux, valor_asignado, renglon[0]):
                                self.vari_valor.append((variable, valor_asignado, aux))
                            else:
                                self.validas_variables = False
                                self.hay_errores = True
                        
                        if aux == False:
                            error_msg = f"Error en la asignacion de valor a la variable {variable} en el renglon {renglon[0]}"
                            self.errores_encontrados.append(error_msg)
                            self.validas_variables = False
                            self.hay_errores = True
    
    def validar_compatibilidad_tipos(self, variable, tipo_valor, valor_asignado, numero_renglon):
        """
        Valida que el tipo de valor asignado sea compatible con el tipo de variable declarada
        Reglas:
        - Mismo tipo = Mismo tipo ✅
        - DECIMAL = ENTERO ✅ (promoción automática)  
        - ENTERO = DECIMAL ❌ (pérdida de precisión)
        - Otros tipos incompatibles ❌
        """
        # Determinar tipo de la variable (lado izquierdo)
        tipo_variable = None
        if variable in self.varENTERAS:
            tipo_variable = "ENTERO"
        elif variable in self.varDECIMALES:
            tipo_variable = "DECIMAL"
        elif variable in self.varCARACTERES:
            tipo_variable = "CARACTER"
        elif variable in self.varCADENAS:
            tipo_variable = "CADENA"
        elif variable in self.varBOOLEANAS:
            tipo_variable = "BOOLEANO"
        
        # Verificar compatibilidad con las reglas específicas
        if tipo_variable == tipo_valor:
            return True  # Mismo tipo: siempre compatible
        elif tipo_variable == "DECIMAL" and tipo_valor == "ENTERO":
            return True  # DECIMAL = ENTERO: promoción automática permitida
        else:
            # Generar mensaje de error específico según el caso
            if tipo_variable == "ENTERO" and tipo_valor == "DECIMAL":
                error_msg = f"Error de tipo en renglon {numero_renglon}: No se puede asignar DECIMAL a ENTERO (pérdida de precisión). Variable '{variable}' es ENTERO pero se le asigna '{valor_asignado}' de tipo DECIMAL."
            else:
                error_msg = f"Error de tipo en renglon {numero_renglon}: La variable '{variable}' es de tipo {tipo_variable} pero se le asigna un valor de tipo {tipo_valor} ('{valor_asignado}')"
            
            self.errores_encontrados.append(error_msg)
            return False
                    
    def detectar_tipo_valor_con_comillas(self, valor):
        """
        Detecta si un valor con comillas es CARACTER o CADENA
        """
        if valor.startswith('"') and valor.endswith('"'):
            contenido = valor[1:-1]  # Quitar las comillas
            if len(contenido) == 1:
                return "CARACTER"
            else:
                return "CADENA"
        return None
    
    def valor_de_variable(self, vares, renglon, varr):
        # Verificar si es una variable existente (asignación entre variables)
        if vares in self.variablesss:
            # Verificar que la variable esté declarada
            if (vares in self.varENTERAS or vares in self.varDECIMALES or 
                vares in self.varCARACTERES or vares in self.varCADENAS or 
                vares in self.varBOOLEANAS):
                
                # Verificar que la variable tenga un valor asignado
                variable_tiene_valor = False
                for var_info in self.vari_valor:
                    if var_info[0] == vares:
                        variable_tiene_valor = True
                        break
                
                # Solo permitir asignación si la variable tiene valor O si es una operación válida previa
                if not variable_tiene_valor:
                    # Buscar si es resultado de una operación válida
                    es_resultado_operacion = False
                    
                    # Buscar en oper_arit (operaciones detectadas antes de validación)
                    # Esto es necesario porque sacar_valor_variable corre antes que analizar_operaciones
                    for operacion in getattr(self, 'oper_arit', []):
                        if len(operacion) > 0 and operacion[0] == vares:
                            es_resultado_operacion = True
                            break
                            
                    # También buscar en oper_arit_validas por si acaso
                    if not es_resultado_operacion:
                        for operacion in getattr(self, 'oper_arit_validas', []):
                            if len(operacion) > 0 and operacion[0] == vares:
                                es_resultado_operacion = True
                                break
                    
                    # Verificar si es una variable con entrada (MOSTRAR-GUARDAR)
                    es_variable_con_entrada = vares in getattr(self, 'variables_con_entrada', [])
                    
                    if not es_resultado_operacion and not es_variable_con_entrada:
                        error_msg = f"Error: La variable '{vares}' está declarada pero no tiene valor asignado y se intenta usar en asignación en renglon {renglon}."
                        self.errores_encontrados.append(error_msg)
                        self.hay_errores = True
                        return False
                
                # Determinar el tipo de la variable que se está asignando (lado derecho)
                if vares in self.varENTERAS:
                    return "ENTERO"
                elif vares in self.varDECIMALES:
                    return "DECIMAL"
                elif vares in self.varCARACTERES:
                    return "CARACTER"
                elif vares in self.varCADENAS:
                    return "CADENA"
                elif vares in self.varBOOLEANAS:
                    return "BOOLEANO"
            else:
                # Variable no declarada
                return False
        
        # Verificar si es un número entero literal
        var1 = self.entero1(vares)
        if var1 != False:
            return "ENTERO"
            
        # Verificar si es un número decimal literal
        var2 = self.decimal1(vares)
        if var2 != False:
            return "DECIMAL"
            
        # Verificar si es un booleano literal
        if vares == "VERDADERO" or vares == "FALSO":
            return "BOOLEANO"
        
        # USAR LEXICO2 COMO MÉTODO PRINCIPAL para detectar CARACTER vs CADENA
        # lexico2 analiza el contenido original y determina correctamente el tipo
        try:
            var3_tipo, var3_valor = self.lexico2(varr, renglon)
            if var3_tipo == "CARACTER":
                return "CARACTER"
            if var3_tipo == "CADENA":
                return "CADENA"
        except:
            # Si lexico2 falla, continuar con detección manual
            pass
        
        # Si lexico2 no funciona, intentar detección manual como último recurso
        tipo_comillas = self.detectar_tipo_valor_con_comillas(vares)
        if tipo_comillas:
            return tipo_comillas
            
        return False

    def entero1(self, var):
        patron = r"^-?[0-9]+$"
        coincidencias = re.match(patron, var)
        if coincidencias:
            return var
        return False

    def decimal1(self, var):
        patron = r"^-?[0-9]+(\.[0-9]+)?$"
        coincidencias = re.match(patron, var)
        if coincidencias:
            return var
        return False

    def variables_no_declaradas(self):
        self.no_declaradas = []
        for renglon in self.renglones:
            for token in renglon:
                if token in self.variablesss:
                    if token in self.varENTERAS or token in self.varDECIMALES or token in self.varCARACTERES or token in self.varCADENAS or token in self.varBOOLEANAS:
                        pass
                    else:
                        if token not in self.no_declaradas:
                            self.no_declaradas.append(token)

    def renglon_separa(self):
        self.renglones = []
        renglon = []
        cont = 1
        for i in range(len(self.tokens)):
                if len(renglon) == 0:
                    renglon.append(cont)
                renglon.append(self.tokens[i])
                if self.tokens[i] == ";" or "INICIA" == self.tokens[i] or "ACABA" == self.tokens[i] or self.tokens[i] == "#":
                    self.renglones.append(renglon)
                    renglon = []
                    cont += 1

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

    def ver_cual_es_var(self):
        self.variablesss = []
        for a in self.tokens_tipo:
            a1, a2, a3 = a 
            if a2 == "Identificador":
                self.variablesss.append(a1)

    def declara_o_no_declara(self, var):
        self.declarada = False
        if var in self.varENTERAS:
            self.declarada = True
            return True
        if var in self.varDECIMALES:
            self.declarada = True
            return True
        if var in self.varCARACTERES:
            self.declarada = True
            return True
        if var in self.varCADENAS:
            self.declarada = True
            return True
        if var in self.varBOOLEANAS:
            self.declarada = True
            return True
        return False
    
    def no_repetir(self):
        self.llama = False
        self.repetidas = []
        self.una_vez = []
        for var in self.varENTERAS:
            if var in self.varBOOLEANAS or var in self.varCADENAS or var in self.varCARACTERES or var in self.varDECIMALES:
                self.llama = True
                if var not in self.repetidas:
                    self.repetidas.append(var)
        for var in self.varDECIMALES:
            if var in self.varBOOLEANAS or var in self.varCADENAS or var in self.varCARACTERES:
                self.llama = True
                if var not in self.repetidas:
                    self.repetidas.append(var)
        for var in self.varCARACTERES:
            if var in self.varBOOLEANAS or var in self.varCADENAS:
                self.llama = True
                if var not in self.repetidas:
                    self.repetidas.append(var)
        for var in self.varCADENAS:
            if var in self.varBOOLEANAS:
                self.llama = True
                if var not in self.repetidas:
                    self.repetidas.append(var)

    def llen_arr_var_declaradas(self):
        i = 0
        if self.tokens[i] != "ACABA":
            while i < len(self.tokens_tipo) and self.tokens[i] != "ACABA":
                if self.tokens[i] == "ENTERO":
                    i += 1
                    while self.tokens[i] != ";":
                        if self.tokens[i] != "," and self.tokens[i] in self.variablesss:
                            self.varENTERAS.append(self.tokens[i])
                        i += 1
                if self.tokens[i] == "DECIMAL":
                    i += 1
                    while self.tokens[i] != ";":
                        if self.tokens[i] != "," and self.tokens[i] in self.variablesss:
                            self.varDECIMALES.append(self.tokens[i])
                        i += 1
                if self.tokens[i] == "CARACTER":
                    i += 1
                    while self.tokens[i] != ";":
                        if self.tokens[i] != "," and self.tokens[i] in self.variablesss:
                            self.varCARACTERES.append(self.tokens[i])
                        i += 1
                if self.tokens[i] == "CADENA":
                    i += 1
                    while self.tokens[i] != ";":
                        if self.tokens[i] != "," and self.tokens[i] in self.variablesss:
                            self.varCADENAS.append(self.tokens[i])
                        i += 1
                if self.tokens[i] == "BOOLEANO":
                    i += 1
                    while self.tokens[i] != ";":
                        if self.tokens[i] != "," and self.tokens[i] in self.variablesss:
                            self.varBOOLEANAS.append(self.tokens[i])
                        i += 1
                i += 1

    def mostrar_ventana_errores(self):
        """
        Muestra una ventana tkinter con los errores encontrados durante el análisis semántico
        """
        # Crear ventana de errores
        ventana_errores = tk.Toplevel()
        ventana_errores.title("Errores del Análisis Semántico")
        ventana_errores.geometry("800x600+150+50")
        ventana_errores.resizable(True, True)
        
        # Configurar el color de fondo
        ventana_errores.configure(bg='#f0f0f0')
        
        # Título principal
        titulo = tk.Label(ventana_errores, text="ERRORES ENCONTRADOS", 
                         font=("Arial", 16, "bold"), fg="red", bg='#f0f0f0')
        titulo.pack(pady=10)
        
        # Marco para el área de texto
        frame_texto = tk.Frame(ventana_errores, bg='#f0f0f0')
        frame_texto.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Área de texto con scrollbar
        scrollbar = tk.Scrollbar(frame_texto)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        texto_errores = tk.Text(frame_texto, wrap=tk.WORD, yscrollcommand=scrollbar.set,
                               font=("Consolas", 11), bg="white", fg="black",
                               borderwidth=2, relief="solid")
        texto_errores.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=texto_errores.yview)
        
        # Insertar los errores en el área de texto
        if self.errores_encontrados:
            for error in self.errores_encontrados:
                texto_errores.insert(tk.END, error + "\n")
        else:
            texto_errores.insert(tk.END, "No se encontraron errores.")
        
        # Hacer el texto de solo lectura
        texto_errores.config(state=tk.DISABLED)
        
        # Botón para cerrar
        boton_cerrar = tk.Button(ventana_errores, text="Cerrar", 
                                command=ventana_errores.destroy,
                                font=("Arial", 12, "bold"), bg="#ff6b6b", fg="white",
                                padx=20, pady=5)
        boton_cerrar.pack(pady=10)
        
        # Enfocar la ventana
        ventana_errores.focus_set()
        ventana_errores.grab_set()  # Modal - no se puede interactuar con otras ventanas

    def tabla_gramatical_semantica(self):    
        reglas_gram = [
            "S -> INICIA Sentencias ACABA",
            "Sentencias -> Sentencia",
            "Sentencias -> Sentencia Sentencias",
            "Sentencia -> DeclaVar",
            "Sentencia -> Asigna",
            "Sentencia -> Entrada",
            "Sentencia -> Comentario",
            "Sentencia -> ϵ",
            "Asigna -> nomVar = Expresion ;",
            "DeclaVar -> tipoDat nomVar ;",
            "DeclaVar -> tipoDat nomVar , nomVarS ;",
            "nomVarS -> nomVar",
            "nomVarS -> nomVar , nomVarS",
            "tipoDat -> ENTERO",
            "tipoDat -> DECIMAL",
            "tipoDat -> CARACTER",
            "tipoDat -> CADENA",
            "tipoDat -> BOOLEANO",
            "nomVar -> var",
            "Expresion -> Oper",
            "Expresion -> Oper sig Expresion",
            "sig -> +",
            "sig -> -",
            "sig -> *",
            "sig -> /",
            "Termino -> Oper",
            "Oper -> nomVar",
            "Oper -> Falso",
            "Oper -> Verdadero",
            "Oper -> Entero",
            "Oper -> Decimal",
            "Numero -> Entero",
            "Numero -> Decimal",
            "Cadena -> CADENA_LITERAL",
            "Verdadero -> VERDADERO",
            "Falso -> FALSO",
            "Entrada -> GUARDAR nomVar ;",
            "Entrada -> MOSTRAR mensaje_mostrar ;",
            "Entrada -> MOSTRAR mensaje_mostrar , mensajes_mostrar ;",
            "mensajes_mostrar -> mensaje_mostrar",
            "mensajes_mostrar -> mensaje_mostrar , mensajes_mostrar",
            "mensaje_mostrar -> Expresion",
            "mensaje_mostrar -> \" \"",
            "mensaje_mostrar -> nomVar",
            "Comentario -> #"
        ]

        reglas_sem = [
            "S.valor -> INICIA.valor Sentencias.valor ACABA.valor",
            "Sentencias.valor -> Sentencia.valor",
            "Sentencias.valor -> Sentencia.valor Sentencias.valor",
            "Sentencia.valor -> DeclaVar.valor",
            "Sentencia.valor -> Asigna.valor",
            "Sentencia.valor -> Entrada.valor",
            "Sentencia.valor -> Comentario.valor",
            "Sentencia.valor -> ϵ.valor",
            "Asigna.valor -> nomVar.valor =.valor Expresion.valor ;.valor",
            "DeclaVar.valor -> tipoDat.valor nomVar.valor ;.valor",
            "DeclaVar.valor -> tipoDat.valor nomVar.valor ,.valor nomVarS.valor ;.valor",
            "nomVarS.valor -> nomVar.valor",
            "nomVarS.valor -> nomVar.valor ,.valor nomVarS.valor",
            "tipoDat.valor -> ENTERO.valor",
            "tipoDat.valor -> DECIMAL.valor",
            "tipoDat.valor -> CARACTER.valor",
            "tipoDat.valor -> CADENA.valor",
            "tipoDat.valor -> BOOLEANO.valor",
            "nomVar.valor -> var.valor",
            "Expresion.valor -> Oper.valor",
            "Expresion.valor -> Oper.valor sig.valor Expresion.valor",
            "sig.valor -> +.valor",
            "sig.valor -> -.valor",
            "sig.valor -> *.valor",
            "sig.valor -> /.valor",
            "Termino.valor -> Oper.valor",
            "Oper.valor -> nomVar.valor",
            "Oper.valor -> Falso.valor",
            "Oper.valor -> Verdadero.valor",
            "Oper.valor -> Entero.valor",
            "Oper.valor -> Decimal.valor",
            "Numero.valor -> Entero.valor",
            "Numero.valor -> Decimal.valor",
            "Cadena.valor -> CADENA_LITERAL.valor",
            "Verdadero.valor -> VERDADERO.valor",
            "Falso.valor -> FALSO.valor",
            "Entrada.valor -> GUARDAR.valor nomVar.valor ;.valor",
            "Entrada.valor -> MOSTRAR.valor mensaje_mostrar.valor ;.valor",
            "Entrada.valor -> MOSTRAR.valor mensaje_mostrar.valor ,.valor mensajes_mostrar.valor ;.valor",
            "mensajes_mostrar.valor -> mensaje_mostrar.valor",
            "mensajes_mostrar.valor -> mensaje_mostrar.valor ,.valor mensajes_mostrar.valor",
            "mensaje_mostrar.valor -> Expresion.valor",
            "mensaje_mostrar.valor -> \".valor \".valor",
            "mensaje_mostrar.valor -> nomVar.valor",
            "Comentario.valor -> #.valor"
        ]

        ventana = tk.Toplevel()
        ventana.title("Tabla gramatical y semántica")
        ventana.geometry("900x975+100+0")
        ventana.resizable(True, True)

        tree = ttk.Treeview(ventana, columns=("Gramatical", "Semantica"), show="headings")
        tree.heading("Gramatical", text="Regla Gramatical")
        tree.heading("Semantica", text="Regla Semántica")
        tree.column("Gramatical", width=250)
        tree.column("Semantica", width=400)
        for rg, rs in zip(reglas_gram, reglas_sem):
            tree.insert("", "end", values=(rg, rs))

        tree.pack(fill="both", expand=True)
        
        

    def arbol_simpatico(self):
        pass

    def lexico2(self, var, renglon_enviado):
        i = 0
        aux_var = ""
        aux_valor_var = ""
        renglon = 1
        panda = True
        memoro_valor = ""
        renglon_enviado = int(renglon_enviado)
        c = self.contenido[i]
        while True:
            if renglon_enviado == renglon:
                while True:
                    if c != " " and c != "\t" and c != "\n" and c != "=":
                        aux_var += c
                    i += 1
                    c = self.contenido[i]
                    if c == "=" or c == " " or c == "\t" or c == "\n" or c == ";":
                        break                              
                i += 1
                c = self.contenido[i]
                if c == " " or c == "\t" or c == "\n":
                    i += 1
                    c = self.contenido[i]
                if c == '=':
                    i += 1
                    c = self.contenido[i]
                if c == " " or c == "\t" or c == "\n":
                    i += 1
                    c = self.contenido[i] 
                if aux_var == var:
                    while True:
                        if c == " " or c == "\t" or c == "\n" or c == ";":
                            break
                        else:
                            if c != '"':
                                aux_valor_var += c
                            i += 1
                            c = self.contenido[i]
                memoro_valor = aux_valor_var
                panda = False
            if panda == False:
                break
            i += 1
            c = self.contenido[i]
            if c == '\n':
                renglon += 1
        if len(memoro_valor) == 0:
            return False, False
        elif len(memoro_valor) == 1:
            return "CARACTER", memoro_valor
        else:
            return "CADENA", memoro_valor
