import tkinter as tk
import difflib

class AnalisisLexico:
    def __init__(self):
        # Cambia las palabras reservadas: quita el @
        self.palRes = ["INICIA", "ACABA", "ENTERO", "DECIMAL", "CADENA", "CARACTER", "BOOLEANO", "MOSTRAR", "GUARDAR", "VERDADERO", "FALSO"]
        self.simbolos = [";"]
        self.operadores = ["+", "-", "*", "/", "^", "%", "<", ">", "=", "!"]
        self.operadoresA = ["+", "-", "*", "/"]
        self.asignador = ["="]
        self.comentario = "#"
        self.caracteres = ["(", ")", "{", "}", "[", "]", ".", ":", "?", "@", "¡", "¿", "'", "“", "‘", "”", "’"]
        self.losNum = "0123456789"
        self.arrNum = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']
        self.letraMinusculas = "abcdefghijklmnñopqrstuvwxyz"
        self.arrLetrita = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'ñ','o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
        self.arrMayu = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'Ñ', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
        self.contenidoVar = self.letraMinusculas + self.losNum + "_"
        self.tokens = []
        self.lineaTokens = []
        self.tokensTipo = []
        self.arrErrores = []
        self.contErrores = 0
        self.tabla_TokensTipoDeclaracionReferencias = []
        self.palabraReservadaquedebedeSer = ""

    def sacarTokens(self, cadena):
        self.cadena = cadena
        self.tokens = []
        self.lineaTokens = []
        aux = ""
        renglon = 1
        i = 0
        aux2 = ""
        aux3 = False
        while i < len(cadena):
            c = cadena[i]

            #if c == "=":
             #   aux3 = True
            if c == "\n":
                if aux != "":
                    self.tokens.append(aux)
                    self.lineaTokens.append(renglon)
                    aux = ""
                renglon += 1
                #aux3 = False
                i += 1

            elif c in " \t" or c == " ":
                if aux != "":
                    self.tokens.append(aux)
                    self.lineaTokens.append(renglon)
                    aux = ""
                if aux2 != "":
                    self.tokens.append(aux2)
                    self.lineaTokens.append(renglon)
                    aux2 = ""
                i += 1

            elif c == "#":
                if aux != "":
                    self.tokens.append(aux)
                    self.lineaTokens.append(renglon)
                    aux = ""
                if aux2 != "":
                    self.tokens.append(aux2)
                    self.lineaTokens.append(renglon)
                    aux2 = ""
                
                # MODIFICADO: Capturar todo el comentario
                comentario = ""
                while i < len(cadena) and cadena[i] != "\n":
                    comentario += cadena[i]
                    i += 1
                self.tokens.append(comentario)
                self.lineaTokens.append(renglon)
                # El bucle principal continuará en el \n o fin de cadena

            elif c == '"':
                if aux != "":
                    self.tokens.append(aux)
                    self.lineaTokens.append(renglon)
                    aux = ""
                
                # MODIFICADO: Capturar toda la cadena incluyendo comillas
                cadena_str = c
                i += 1
                while i < len(cadena):
                    cadena_str += cadena[i]
                    if cadena[i] == '"':
                        i += 1
                        break
                    if cadena[i] == "\n":
                         renglon += 1
                    i += 1
                self.tokens.append(cadena_str)
                self.lineaTokens.append(renglon)

            elif c in self.simbolos:
                if aux != "":
                    self.tokens.append(aux)
                    self.lineaTokens.append(renglon)
                    aux = ""
                self.tokens.append(c)
                self.lineaTokens.append(renglon)
                i += 1

            elif c in self.operadores and aux2 == "":# and aux3 == True:
                self.tokens.append(aux)
                self.lineaTokens.append(renglon)
                aux = ""
                aux2 += c
                i += 1

            elif aux2 != "":
                if c in self.operadores:
                    aux2 += c
                else:
                    self.tokens.append(aux2)
                    self.lineaTokens.append(renglon)
                    aux2 = ""
                    aux += c
                i += 1

            elif c == ",":
                hay_num = False
                if aux != "":
                    for j in aux:
                        if str(j) in self.arrNum:
                            hay_num = True
                    if hay_num == True:
                        if aux[0] in self.arrLetrita:
                            self.tokens.append(aux)
                            self.lineaTokens.append(renglon)
                            aux = ""
                            self.tokens.append(c)
                            self.lineaTokens.append(renglon)
                        else:
                            aux += c
                    if hay_num == False:
                        self.tokens.append(aux)
                        self.lineaTokens.append(renglon)
                        aux = ""
                        self.tokens.append(c)
                        self.lineaTokens.append(renglon)
                else:
                    self.tokens.append(aux)
                    self.lineaTokens.append(renglon)
                    aux = ""
                    self.tokens.append(c)
                    self.lineaTokens.append(renglon)
                i += 1

            else:
                aux += c
                i += 1

        if aux != "":
            self.tokens.append(aux)
            self.lineaTokens.append(renglon)

        self.tokens, self.lineaTokens = self.filtrar_vacios(self.tokens, self.lineaTokens)
        if cadena == "" or self.tokens == []:
            return "", ["Error no se encontraron tokens. ε"], 1


        return self.analizarTokens()

    def filtrar_vacios(self, tokens, lineas):
        tokens2 = []
        lineas2 = []
        for tok, lin in zip(tokens, lineas):
            if tok.strip() != "":
                tokens2.append(tok)
                lineas2.append(lin)
        return tokens2, lineas2

    def analizarTokens(self):
        resultado = []
        for i, token in enumerate(self.tokens):
            if i < len(self.lineaTokens):
                linea = self.lineaTokens[i]
            else:
                linea = 1

            if self.palReses(token) == True:
                resultado.append(f"Línea {linea}: Palabra reservada -> {token}")
                self.tokensTipo.append((token, "Palabra Reservada", int(linea)))

            elif self.parecidoPalRes(token) == True:
                resultado.append(f"Error léxico en línea {linea}: Palabra reservada no identificada -> {token}. "f"¿Quiziste decir '{self.palabraReservadaquedebedeSer}'?"
                )
                self.contErrores += 1
                self.arrErrores.append(f"Error léxico en línea {linea}: Palabra reservada no identificada -> {token}. "f"¿Quiziste decir '{self.palabraReservadaquedebedeSer}'?")

            elif self.es_identificador(token):
                resultado.append(f"Línea {linea}: Identificador válido -> {token}")
                self.tokensTipo.append((token, "Identificador", int(linea)))

            elif token in self.simbolos or token == "," or token == "#":
                resultado.append(f"Línea {linea}: Carácter -> {token}")
                self.tokensTipo.append((token, "Carácter", int(linea)))
            
            # MODIFICADO: Detectar comentarios
            elif token.startswith("#"):
                resultado.append(f"Línea {linea}: Comentario -> {token}")
                self.tokensTipo.append((token, "Comentario", int(linea)))

            elif token in self.operadoresA:
                resultado.append(f"Línea {linea}: Operador -> {token}")
                self.tokensTipo.append((token, "Operador", int(linea)))

            elif token == "=":
                resultado.append(f"Línea {linea}: Operador -> {token}")
                self.tokensTipo.append((token, "Operador", int(linea)))

            elif self.entero(token):
                resultado.append(f"Línea {linea}: Entero -> {token}")
                self.tokensTipo.append((token, "Carácter", int(linea)))

            elif self.es_decimal(token):
                resultado.append(f"Línea {linea}: Decimal -> {token}")
                self.tokensTipo.append((token, "Carácter", int(linea)))

            # MODIFICADO: Detectar cadenas completas
            elif token.startswith('"') and token.endswith('"'):
                resultado.append(f"Línea {linea}: Cadena -> {token}")
                self.tokensTipo.append((token, "Cadena", int(linea)))

            elif token == '"':
                resultado.append(f"Línea {linea}: Caracter -> \"")
                self.tokensTipo.append((token, "Carácter", int(linea)))

            elif self.operador_no_valido(token):
                resultado.append(f"Error léxico en línea {linea}: Operador no válido -> {token}")
                self.contErrores += 1
                self.arrErrores.append(f"Error léxico en línea {linea}: Operador no válido -> {token}")

            else:
                es_numero_no_valido = False
                if any(c in self.arrNum for c in token):
                    if not self.entero(token) and not self.es_decimal(token):
                        resultado.append(f"Error léxico en línea {linea}: Número no válido -> {token}")
                        self.contErrores += 1
                        self.arrErrores.append(f"Error léxico en línea {linea}: Número no válido -> {token}")
                        es_numero_no_valido = True

                if not es_numero_no_valido:
                    if len(token) > 1:
                        resultado.append(f"Error léxico en línea {linea}: Identificador no válido -> {token}")
                        self.contErrores += 1
                        self.arrErrores.append(f"Error léxico en línea {linea}: Identificador no válido -> {token}")

                    elif len(token) == 1:
                        resultado.append(f"Error léxico en línea {linea}: Carácter no válido -> {token}")
                        self.contErrores += 1
                        self.arrErrores.append(f"Error léxico en línea {linea}: Carácter no válido -> {token}")


        return self.tokensTipo, self.arrErrores, self.contErrores, self.tokens

    def parecidoPalRes(self, token):
        sugerencias = difflib.get_close_matches(token, self.palRes, n=1, cutoff=0.7)
        if sugerencias:
            self.palabraReservadaquedebedeSer = sugerencias[0]
            return True
        else:
            self.palabraReservadaquedebedeSer = ""
            return False
        
    def operador_no_valido(self, token):
        for c in token:
            if c not in self.operadores:
                return False
        if token not in ["+", "-", "*", "/", "="]:
            return True
        return False

    def palReses(self, token):
        return token in self.palRes

    def es_identificador(self, token):
        patron = r'^[a-z][a-z0-9_]*$'
        if not token or len(token) < 1:
            return False
        if token[0] not in self.letraMinusculas:
            return False
        for c in token[1:]:
            if c not in self.letraMinusculas and c not in self.losNum:
                return False
        return True

    def es_decimal(self, token):
        if token == ".":
            return False
        hay_punto = False
        for i in token:
            if i not in self.arrNum and i != '.':
                return False
            if i == '.':
                if hay_punto:
                    return False
                hay_punto = True
        return hay_punto

    def entero(self, token):
        for i in token:
            if i == '.':
                return False
            if i not in self.arrNum:
                return False
        return True
    

    def tokens_minimos(self, texto):
        self.tokensTipo2 = []
        linea = 1
        i = 0
        while i < len(texto):
            c = texto[i]

            if c == "\n":
                linea += 1
                i += 1

            elif c == " " or c == "\t":
                i += 1

            # Palabra reservada o identificador (empieza con letra)
            elif c.isalpha():
                lexema = c
                i += 1
                while i < len(texto) and (texto[i].isalpha() or texto[i].isdigit()):
                    lexema += texto[i]
                    i += 1
                if lexema in self.palRes:
                    self.tokensTipo2.append((lexema, "Palabra Reservada", linea))
                else:
                    self.tokensTipo2.append((lexema, "Identificador", linea))

            # Número entero o decimal (la parte entera o decimal)
            elif c.isdigit():
                num = c
                i += 1
                while i < len(texto) and texto[i].isdigit():
                    num += texto[i]
                    i += 1
                self.tokensTipo2.append((num, "Identificador", linea))
                # Si sigue un punto, lo separa como token, luego lee la parte decimal (si existe)
                if i < len(texto) and texto[i] == ".":
                    self.tokensTipo2.append((".", "Caracter", linea))
                    i += 1
                    dec = ""
                    while i < len(texto) and texto[i].isdigit():
                        dec += texto[i]
                        i += 1
                    if dec != "":
                        self.tokensTipo2.append((dec, "Identificador", linea))

            # Operador (incluye '=')
            elif c in self.operadores or c == "=":
                self.tokensTipo2.append((c, "Operador", linea))
                i += 1

            # Caracter especial o separador
            else:
                self.tokensTipo2.append((c, "Caracter", linea))
                i += 1

        return self.tokensTipo2
