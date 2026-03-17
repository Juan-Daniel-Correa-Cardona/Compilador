import re

class SintacticoRetroceso:

    def __init__(self, tokens_tipo, tokens):

        print(tokens)
    
        self.alternativa_var_mensaje = 0

        self.retrocesoNumero = False
        self.ya_paso = 0

        self.tokens_tipo = tokens_tipo  
        self.tokens = tokens  
        self.posicion = 0
        self.tokens.append("&")  # Agregar símbolo de fin de entrada
        if self.tokens[0] == "INICIA" and self.tokens[1] == "ACABA" and self.tokens[2] == "&":
            self.tokens = []
            self.tokens = ["INICIA", "ϵ","ACABA", "&"]

        self.var = []

        self.S = "n" 
        self.I = 1 
        self.a = [] 
        self.B = [] 
        self.B_numero = []

        self.noTerminales = [
            "S", "Sentencias", "Sentencia", "DeclaVar", "nomVarS",
            "tipoDat", "nomVar", "Asigna", "Expresion", "ExpresionR",
            "sig", "Termino", "Oper", "Numero", "Entero", "Decimal", "Cadena", "Verdadero", "Falso",
            "Entrada", "Mostrar", "Comentario", "mensaje_mostrar", "mensajes_mostrar"
        ]

        self.variablesDefinidas()
        nose = len(self.var)

        self.noTerminal_alternativa = {
            "S": 1,
            "Sentencias": 2,
            "Sentencia": 5,
            "DeclaVar": 2,
            "nomVarS": 2,
            "tipoDat": 5,
            "nomVar": nose,
            "Asigna": 1,
            "Expresion": 2,
            "ExpresionR": 2,
            "sig": 4,
            "Termino": 1,
            "Oper": 6,
            "Numero": 2,
            "Cadena": 1,
            "Verdadero": 1,
            "Falso": 1,
            "Entrada": 3,
            "Mostrar": 2,
            "mensajes_mostrar": 2,
            "mensaje_mostrar": 3,
            "Comentario": 1,
            "Entero": 1,
            "Decimal": 1
        }

        self.regla = 1  
        self.numeroRegla = 1  # alternativa actual seleccionada (se usa en ver_a_quienLlamo)

        self.procedimiento()

    def procedimiento(self):
        self.S = "n"
        self.I = 1
        self.a = []
        self.B = ["S", "&"] 
        self.B_numero = ["S", 1]

        contademientras = 0
        while (self.S != "t" and self.S != "e"):    
            print("(",self.S,",",self.I,",",self.a,",",self.B,")", end=" ")

            if self.I < len(self.tokens):
                if self.B[0] in self.noTerminales and self.S != "r":
                    self.r1_ExpasionArbol()
                    print(self.regla)

                elif self.B[0] == self.tokens[self.I - 1] and self.S != "r":

                    self.r2_ConcordanciaDeUSimbolo()
                    print(self.regla)

                elif self.B[0] == '&' and self.I == (len(self.tokens) - 1):
                    self.r3_TerminacionExitosa()
                    print(self.regla)
                
                elif self.B[0] != self.tokens[self.I - 1] and self.B[0] != "&" and self.S != "r":
                    self.r4_NoConcordanciaDeUnSimbolo()
                    print(self.regla)

                elif self.S == "r" and self.a[- 1] not in self.noTerminales:
                    self.r5_RestrocesoAEntrada()
                    print(self.regla)

                elif self.S == "r" and self.a[- 1] in self.noTerminales:
                    alternativa = self.noTerminal_alternativa[self.a[-1]]

                    if alternativa == 1 and self.a[-1] == "S":
                        self.r6B_SigAlter_noAltenrnativa()
                        print(self.regla)
                    
                    elif alternativa > 1 and alternativa == self.B_numero[-1]:
                        self.r6C_RetrocesoAEntrada()
                        print(self.regla)
                    
                    elif alternativa > 1:

                                self.r6A_SigAlter_aternativapara()
                                print(self.regla)

                    elif alternativa == 1 and self.a[-1] != "S":
                        self.r6C_RetrocesoAEntrada()
                        print(self.regla)

                    else:
                        print("esta opcion no debe de ocurrir, pendejo si lo lees 1")
                        break
                else:
                    print("esta opcion no debe de ocurrir, pendejo si lo lees 2")
                    print()
                    print(self.tokens)
                    break
            else:
                if self.B[0] == "&" and self.I == len(self.tokens):
                    self.r3_TerminacionExitosa()
                    print(self.regla)
                else:
                    self.r6B_SigAlter_noAltenrnativa()
                    print(self.regla)

            contademientras += 1
        print("(",self.S,",",self.I,",",self.a,",",self.B,")")
        print("Fin del análisis sintáctico")
        print(self.tokens)
        print(contademientras)

    def r1_ExpasionArbol(self):
        #(n,i,a,AB) -> (n,i,aA,aB)
        self.a.append(self.B[0])
        self.vara = self.B[0]
        self.numeroRegla = 1
        self.B_numero.append(self.vara)
        self.B_numero.append(self.numeroRegla)
        cosas = self.ver_a_quienLlamo()
        self.B = cosas + self.B[1:]
        self.regla = 1

    def r2_ConcordanciaDeUSimbolo(self):
        #(n,i,a,aB) -> (n,i+1,aa,B)
        self.I += 1
        self.a.append(self.B[0])
        self.B = self.B[1:]
        self.regla = 2

    def r3_TerminacionExitosa(self):
        #(n,m+1,a,#) -> (t,n+1,a,ϵ)
        self.S = "t"
        self.B = "ϵ"
        self.I += 1
        self.regla = 3

    def r4_NoConcordanciaDeUnSimbolo(self):
        #(n,i,a,aB) -> (r,i,a,aB)
        self.S = "r"
        self.regla = 4

    def r5_RestrocesoAEntrada(self):
        #(n,i,aa,B) -> (n,i-1,a,aB)
        self.I -= 1
        self.B = [self.a[-1]] + self.B
        self.a = self.a[:-1]
        self.regla = 5

    def r6A_SigAlter_aternativapara(self):
        #(r,i,aAj,σjB) -> (n,i,aAj+1,σj+1B)
        self.S = "n"
        self.regla = "6a"
        self.vara = self.a[-1]
        cosas_anteriores = self.ver_a_quienLlamo()
        self.numeroRegla += 1
        cosas_nuevas = self.ver_a_quienLlamo()
        
        for c in cosas_anteriores:
            if c in self.B:
                self.B.remove(c)
        self.B = cosas_nuevas + self.B

        numero = self.B_numero[-1] + 1
        self.B_numero[-1] = numero


    def r6B_SigAlter_noAltenrnativa(self):
        #(r,i,aAj,σjB) -> (e,i,aAj1,σj+1B)
        self.S = "e"
        self.regla = "6b"

    def r6C_RetrocesoAEntrada(self):
        #(r,i,aAj,σjB) -> (r,i,a,AB)
        
        self.vara = self.a[-1]
        cosas = self.ver_a_quienLlamo()

        if len(self.B_numero) >= 2:
            self.B_numero = self.B_numero[:-2]
        
        for c in cosas:
            if c in self.B:
                self.B.remove(c)
        
        ultimo_simbolo = self.a.pop()  
        self.B = [ultimo_simbolo] + self.B  
        self.regla = "6c"
        self.numeroRegla = self.B_numero[-1]

    """
    def r6A_SigAlter_aternativapara(self):
        #(r,i,aAj,σjB) -> (r,i,a,AB)        
        cosas = self.ver_a_quien_quito()
        # En vez de eliminar uno por uno, mejor reconstruimos B sin la expansión previa
        for c in cosas:
            if c in self.B:
                self.B.remove(c)
        # Se devuelve el último símbolo no terminal para intentar otra alternativa
        ultimo_simbolo = self.a.pop()  # Se elimina el último no terminal de a
        self.B = [ultimo_simbolo] + self.B  # Se agrega al frente de B para re-expandir
        self.regla = "6c"

    def r6C_RetrocesoAEntrada(self):
        #(r,i,aAj,σjB) -> (n,i,aAj+1,σj+1B)
        self.regla = "6a"
        cosas_quita, cosas_anteriores = self.ver_quien_quito_alternativa()
        # Removemos solo las cosas que están en B para evitar errores
        for c in cosas_quita:
            if c in self.B:
                self.B.remove(c)
        self.B = cosas_anteriores + self.B
        # Incrementamos la alternativa actual
        numero = self.B_numero[-1] + 1
        self.B_numero[-1] = numero

    def ver_a_quien_quito(self):
        self.vara = self.a[-1]
        cosas = self.ver_a_quienLlamo()
        # Ahora eliminamos las dos últimas entradas de B_numero: el no terminal y la alternativa
        if len(self.B_numero) >= 2:
            self.B_numero = self.B_numero[:-2]
        return cosas if isinstance(cosas, list) else [cosas]

    def ver_quien_quito_alternativa(self):
        self.vara = self.a[-1]
        cosas_anteriores = self.ver_a_quienLlamo()
        self.numeroRegla += 1
        cosas_nuevas = self.ver_a_quienLlamo()
        return cosas_nuevas, cosas_anteriores

    """

    def variablesDefinidas(self):
        # Implementación de la verificación de variables definidas
        for datos in self.tokens_tipo:
            v1, v2, v3 = datos
            if v2 == "Identificador" and v1 not in self.var:
                self.var.append(v1)

        if len(self.var) == 0:
            self.var.append("")

    def ver_a_quienLlamo(self):
        nt = self.vara
        alt = self.numeroRegla

        if nt == "nomVar":
            alt = 1

        mapping = {
            "S": {1: self.S1},
            "Sentencias": {1: self.sentencias1, 2: self.sentencias2},
            "Sentencia": {
                1: self.sentencia1,
                2: self.sentencia2,
                3: self.sentencia3,
                4: self.sentencia5,
                5: self.sentencia6
            },
            "DeclaVar": {1: self.declaVar1, 2: self.declaVar2},
            "nomVarS": {1: self.nomVarS1, 2: self.nomVarS2},
            "tipoDat": {
                1: self.tipoDat1,
                2: self.tipoDat2,
                3: self.tipoDat3,
                4: self.tipoDat4,
                5: self.tipoDat5
            },
            "nomVar": {1: self.nomVar1},
            "Asigna": {1: self.asigna1},
            "Expresion": {1: self.expresion1, 2: self.expresion2},
            "ExpresionR": {1: self.expresionR1, 2: self.expresionR2},
            "sig": {1: self.sig1, 2: self.sig2, 3: self.sig3, 4: self.sig4},
            "Termino": {1: self.termino1},
            "Oper": {1: self.oper1, 2: self.oper2, 3: self.oper3, 4: self.oper4, 5: self.oper5, 6: self.opr6},
            "Numero": {1: self.numero1, 2: self.numero2},
            "Cadena": {1: self.cadena1},
            "Verdadero": {1: self.verdadero1},
            "Falso": {1: self.falso1},
            "Entrada": {1: self.entrada1,
                        2: self.entrada2,
                        3: self.entrada3},
            "Mostrar": {
                1: self.entrada2,
                2: self.entrada3
            },
            "mensajes_mostrar": {
                1: self.mensajes_mostrar1,
                2: self.mensajes_mostrar2
                },
            "mensaje_mostrar": {
                1: self.mensaje_mostrar1,
                2: self.mensaje_mostrar2,
                3: self.mensaje_mostrar4
                },
            "Comentario": {1: self.comentario1},
            "Entero": {1: self.entero1},
            "Decimal": {1: self.decimal1}
        }

        # Validación
        if nt not in mapping or alt not in mapping[nt]:
            return []

        # Ejecuta la producción
        resultado = mapping[nt][alt]()

        # Manejo de epsilon
        if resultado == ():  # Producción vacía
            return ["ε"]

        # Normaliza a lista
        if isinstance(resultado, (list, tuple)):
            return list(resultado)
        else:
            return [resultado]

    def S1(self):
        return "INICIA", "Sentencias", "ACABA"

    def sentencias2(self):
        return "Sentencia"

    def sentencias1(self):
        return "Sentencia", "Sentencias"

    def sentencia1(self):
        return "DeclaVar"

    def sentencia2(self):
        return "Asigna"

    def sentencia3(self):
        return "Entrada"

#    def sentencia4(self):
 #       return "Mostrar"

    def sentencia5(self):
        return "Comentario"
    
    def sentencia6(self):
        return "ϵ"

    def asigna1(self):
        return "nomVar", "=", "Expresion", ";"

    def declaVar1(self):
        return "tipoDat", "nomVar", ";"

    def declaVar2(self):
        return "tipoDat", "nomVar", ",", "nomVarS", ";"

    def nomVarS1(self):
        return "nomVar"

    def nomVarS2(self):
        return "nomVar", ",", "nomVarS"

    def tipoDat1(self):
        return "ENTERO"

    def tipoDat2(self):
        return "DECIMAL"

    def tipoDat3(self):
        return "CARACTER"

    def tipoDat4(self):
        return "CADENA"

    def tipoDat5(self):
        return "BOOLEANO"

    def nomVar1(self):
        var = self.var[self.numeroRegla-1]
        return var
    
    def expresion1(self):
        return "Oper"

    def expresion2(self):
        return "Oper", "sig", "Expresion"
    
    def expresionR2(self):
        return "sig", "Oper"

    def expresionR1(self):
        return "sig", "Oper", "ExpresionR"

    def sig1(self):
        return "+"

    def sig2(self):
        return "-"

    def sig3(self):
        return "*"

    def sig4(self):
        return "/"

    def termino1(self):
        return "Oper"
    
    def oper1(self):
        return "nomVar"
    
    def oper2(self):
        return "Falso"
    
    def oper3(self):
        return "Verdadero"

    def oper4(self):
        return "Entero"

    def oper5(self):
        return "Decimal"
    
    def opr6(self):
        return "\"", "\""

    def numero1(self):
        return "Entero"

    def numero2(self):
        return "Decimal"

    def cadena1(self):
        return "CADENA_LITERAL"

    def verdadero1(self):
        return "VERDADERO"

    def falso1(self):
        return "FALSO"

    def entrada1(self):
        return "GUARDAR", "nomVar", ";"
    
    def entrada2(self):
        return "MOSTRAR", "mensaje_mostrar", ";"

    def entrada3(self):
        return "MOSTRAR", "mensaje_mostrar", ",", "mensajes_mostrar", ";"

    def mensajes_mostrar1(self):
        return "mensaje_mostrar"
    
    def mensajes_mostrar2(self):
        return "mensaje_mostrar", ",", "mensajes_mostrar"

    def mensaje_mostrar1(self):
        return "Expresion"

    def mensaje_mostrar2(self):
        return "\"", "\""
    
    def mensaje_mostrar4(self):
        return "nomVar"

    def comentario1(self):
        return '#'

    def entero1(self):
        patron = r"^-?[0-9]+$"
        coincidencias = re.match(patron, self.tokens[self.I-1])
        if coincidencias:
            return self.tokens[self.I-1]
        return None

    def decimal1(self):
        patron = r"^-?[0-9]+(\.[0-9]+)?$"
        coincidencias = re.match(patron, self.tokens[self.I-1])
        if coincidencias:
            return self.tokens[self.I-1]
        return None

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

def mostrar_prints_en_ventana():
    ventana = tk.Toplevel()
    ventana.title("Prints del programa")
    ventana.geometry("1400x750")
    texto = ScrolledText(ventana, font=("Consolas", 12))
    texto.pack(expand=True, fill="both")
    texto.insert(tk.END, "Aquí aparecerán los prints del programa...\n")
    texto.insert(tk.END, "print 1\n")
    texto.insert(tk.END, "print 2\n")
    texto.insert(tk.END, "print 3\n")
    texto.config(state=tk.DISABLED)