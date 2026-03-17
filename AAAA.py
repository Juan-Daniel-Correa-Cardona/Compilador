import tkinter as tk
from tkinter import ttk, scrolledtext
from opti_eliminacion_secuencia_nula import OptimizadorEliminacionSecuenciasNulas
from opti_reduccion_potencias import OptimizadorReduccionPotencias
from opti_precalculo_constantes import OptimizadorPrecalculoExpresiones
from opti_propagacion_copias import OptimizadorPropagacionCopias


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

optimizador = OptimizadorPrecalculoExpresiones(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
codigo_optimizado = optimizador.obtener_codigo_optimizado()
tokens_optimizado = optimizador.obtener_tokens_optimizados()
tokens_tipo_optimizado = optimizador.obtener_tokens_tipo_optimizados()

obtimizador2 = OptimizadorEliminacionSecuenciasNulas(codigo_optimizado, tokens_optimizado, tokens_tipo_optimizado)
codigo_optimizado2 = obtimizador2.obtener_codigo_optimizado()
tokens_optimizado2 = obtimizador2.obtener_tokens_optimizados()
tokens_tipo_optimizado2 = obtimizador2.obtener_tokens_tipo_optimizados()

optimizador3 = OptimizadorReduccionPotencias(codigo_optimizado2, tokens_optimizado2, tokens_tipo_optimizado2)
codigo_optimizado3 = optimizador3.obtener_codigo_optimizado()
tokens_optimizado3 = optimizador3.obtener_tokens_optimizados()
tokens_tipo_optimizado3 = optimizador3.obtener_tokens_tipo_optimizados()

optimizador4 = OptimizadorPropagacionCopias(codigo_optimizado3, tokens_optimizado3, tokens_tipo_optimizado3)
codigo_optimizado4 = optimizador4.obtener_codigo_optimizado()
tokens_optimizado4 = optimizador4.obtener_tokens_optimizados()
tokens_tipo_optimizado4 = optimizador4.obtener_tokens_tipo_optimizados()

# Iniciar el loop de tkinter para mostrar ventanas
root.mainloop()
