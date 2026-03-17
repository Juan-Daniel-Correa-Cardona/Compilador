import tkinter as tk
from tkinter import ttk
import re

class Semantico:
    def __init__(self,tokens_tipo, tokens):
        self.tokens_tipo = tokens_tipo
        self.tokens = tokens
        self.varENTERAS = []
        self.varDECIMALES = []
        self.varCARACTERES = []
        self.varCADENAS = []
        self.varBOOLEANAS = []
        self.analizar()

    def analizar(self):
        self.ver_cual_es_var()
        self.llen_arr_var_declaradas()
        self.no_repetir()
        self.ver_oper_arit()
        self.renglon_separa()
        self.variables_no_declaradas()
        self.oper_arit_valida()
        self.sacar_valor_variable()
        self.validar_valor_variables()
        self.validar_variable_operacion()
        self.asignacion_valor_dif_oper()

        if self.llama == True:
            print("Error: Variables repetidas -> ", self.repetidas)
        else:
            print("No hay variables repetidas")
            
        print(self.oper_arit)
        print(self.renglones)
        print(self.no_declaradas)
        print(self.oper_arit_validas)
        print(self.vari_valor)

        if len(self.oper_arit) == len(self.oper_arit_validas):
            print("Las operaciones aritmeticas son validas")
        else:
            print("Error: Hay operaciones aritmeticas con variables no declaradas o no jalan(no son valores aceptados en las operaciones)")

        if self.valores_aceptados == True:
            print("Los valores asignados a las variables son correctos")
        else:
            print("Error: Hay valores asignados a variables que no son aceptados")

        if self.vari_in_oper_valida == False:
            print("Error: Hay variables en las operaciones que no son declaradas con el valor adecuado")

    def analizar_oper_aritmeticas(self):
        pass

    def asignacion_valor_dif_oper(self):
        pass

    def validar_variable_operacion(self):
        print(self.variablesss)
        print(self.oper_arit)
        print(self.varENTERAS)
        print(self.varDECIMALES)
        self.vari_in_oper_valida = True
        for operacion in self.oper_arit:
            for token in operacion:
                if token in self.variablesss:
                    if token not in self.varENTERAS and token not in self.varDECIMALES:
                        self.vari_in_oper_valida = False
        
    def validar_valor_variables(self):
        self.valores_aceptados = False
        for var, valor, tipo in self.vari_valor:
            if tipo == "ENTERO" or tipo == "DECIMAL":
                self.valores_aceptados = True
            elif tipo == False:
                self.valores_aceptados = False

    def sacar_valor_variable(self):
        self.vari_valor = []
        for renglon in self.renglones:
            for i in range(len(renglon)):
                if renglon[i] == "=":
                    if renglon[i-1] in self.variablesss:
                        aux = self.valor_de_variable(renglon[i+1])
                        if aux != False and renglon[i+2] == ";":
                            self.vari_valor.append((renglon[i-1], renglon[i+1], aux))        
                    
    def valor_de_variable(self, vares):
        var1 = self.entero1(vares)
        if var1 != False:
            return "ENTERO"
        var2 = self.decimal1(vares)
        if var2 != False:
            return "DECIMAL"
        if var1 == False and var2 == False:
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

    def oper_arit_valida(self):
        self.oper_arit_validas = []
        for operacion in self.oper_arit:
            valida = True
            for token in operacion:
                if token not in self.variablesss and token != "+" and token != "-" and token != "*" and token != "/" and token != "=":
                    tipo = self.valor_de_variable(token)
                    if tipo == "DECIMAL" or tipo == "ENTERO":
                        pass
                    elif tipo == False:
                        valida = False
            if valida == True:
                self.oper_arit_validas.append(operacion)
        print("Operaciones aritmeticas validas: ", self.oper_arit_validas)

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
        for i in range(len(self.tokens)):
                renglon.append(self.tokens[i])
                if self.tokens[i] == ";" or "INICIA" == self.tokens[i] or "ACABA" == self.tokens[i] or self.tokens[i] == "#":
                    self.renglones.append(renglon)
                    renglon = []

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

        ventana = tk.Tk()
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
        ventana.mainloop()

    def arbol_simpatico(self):
        print("Si llego aqui voy bien")

alv = Semantico(
    [('INICIA', 'Palabra Reservada', 1), ('ENTERO', 'Palabra Reservada', 2), ('n1', 'Identificador', 2), (',', 'Carácter', 2), ('n2', 'Identificador', 2), (',', 'Carácter', 2), ('suma', 'Identificador', 2), (';', 'Carácter', 2), ('BOOLEANO', 'Palabra Reservada', 3), ('banda', 'Identificador', 3), (';', 'Carácter', 3), ('banda', 'Identificador', 4), ('=', 'Operador', 4), ('FALSO', 'Palabra Reservada', 4), (';', 'Carácter', 4), ('n1', 'Identificador', 5), ('=', 'Operador', 5), ('65', 'Carácter', 5), (';', 'Carácter', 5), ('n2', 'Identificador', 6), ('=', 'Operador', 6), ('908', 'Carácter', 6), (';', 'Carácter', 6), ('suma', 'Identificador', 7), ('=', 'Operador', 7), ('n1', 'Identificador', 7), ('+', 'Operador', 7), ('n2', 'Identificador', 7), (';', 'Carácter', 7), ('MOSTRAR', 'Palabra Reservada', 8), ('"', 'Carácter', 8), ('"', 'Carácter', 8), (',', 'Carácter', 8), ('suma', 'Identificador', 8), (';', 'Carácter', 8), ('ACABA', 'Palabra Reservada', 9)],
    ['INICIA', 'ENTERO', 'n1', ',', 'n2', ',', 'suma', ';', 'BOOLEANO', 'banda', ';', 'banda', '=', 'FALSO', ';', 'n1', '=', '65', ';', 'n2', '=', '908', ';', 'suma', '=', 'n1', '+', 'n2', ';', 'MOSTRAR', '"', '"', ',', 'suma', ';', 'ACABA', '&']
    )

alv.tabla_gramatical_semantica()