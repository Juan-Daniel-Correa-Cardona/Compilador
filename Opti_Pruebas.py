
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
    optimizador = OptimizadorReduccionPotencias(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()






# Ejemplo de uso y prueba
if __name__ == "__main__":
    # Código de ejemplo para probar ELIMINACIÓN DE SECUENCIAS NULAS
    codigo_ejemplo = """INICIA
ENTERO a, b, c, d, e, f, g, h;
a = 2 + 3;
b = a;
c = 0;
d = 4 + c;
e = d - 0;
f = e + 0 - 0;
g = f * 1;
h = g * 3;
a = h;
MOSTRAR 'Resultado:', a;
ACABA"""

    # Tokens de ejemplo (simulados)
    tokens_ejemplo = [
        'INICIA', 'ENTERO', 'a', ',', 'b', ',', 'c', ',', 'd', ',', 'e', ',', 'f', ',', 'g', ',', 'h', ';',
        'a', '=', '2', '+', '3', ';',
        'b', '=', 'a', ';',
        'c', '=', '0', ';',
        'd', '=', '4', '+', 'c', ';',
        'e', '=', 'd', '-', '0', ';',
        'f', '=', 'e', '+', '0', '-', '0', ';',
        'g', '=', 'f', '*', '1', ';',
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
        ('c', 'Identificador', 5), ('=', 'Operador', 5), ('0', 'Número', 5), (';', 'Carácter', 5),
        ('d', 'Identificador', 6), ('=', 'Operador', 6), ('4', 'Número', 6), ('+', 'Operador', 6), ('c', 'Identificador', 6), (';', 'Carácter', 6),
        ('e', 'Identificador', 7), ('=', 'Operador', 7), ('d', 'Identificador', 7), ('-', 'Operador', 7), ('0', 'Número', 7), (';', 'Carácter', 7),
        ('f', 'Identificador', 8), ('=', 'Operador', 8), ('e', 'Identificador', 8), ('+', 'Operador', 8), ('0', 'Número', 8), ('-', 'Operador', 8), ('0', 'Número', 8), (';', 'Carácter', 8),
        ('g', 'Identificador', 9), ('=', 'Operador', 9), ('f', 'Identificador', 9), ('*', 'Operador', 9), ('1', 'Número', 9), (';', 'Carácter', 9),
        ('h', 'Identificador', 10), ('=', 'Operador', 10), ('g', 'Identificador', 10), ('*', 'Operador', 10), ('3', 'Número', 10), (';', 'Carácter', 10),
        ('a', 'Identificador', 11), ('=', 'Operador', 11), ('h', 'Identificador', 11), (';', 'Carácter', 11),
        ('MOSTRAR', 'Palabra Reservada', 12), ("'Resultado:'", 'Cadena', 12), (',', 'Carácter', 12), ('a', 'Identificador', 12), (';', 'Carácter', 12),
        ('ACABA', 'Palabra Reservada', 13)
    ]

    print("=== PRUEBA DE OPTIMIZACIÓN ELIMINACIÓN DE SECUENCIAS NULAS ===")
    print("Código original:")
    print(codigo_ejemplo)
    print("\nTokens originales:")
    print(tokens_ejemplo)
    
    # Crear la ventana principal de tkinter para que funcionen las ventanas emergentes
    root = tk.Tk()
    root.withdraw()  # Ocultar la ventana principal
    
    # Ejecutar optimización de eliminación de secuencias nulas
    print("Probando Eliminación de Secuencias Nulas:")
    optimizador = OptimizadorEliminacionSecuenciasNulas(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()


# Ejemplo de uso y prueba
if __name__ == "__main__":
    # Código de ejemplo para probar PROPAGACIÓN DE COPIAS
    codigo_ejemplo = """INICIA
ENTERO a, b, c, d, e;
a = 5;
b = a;
c = b + 3;
d = c * 2;
b = a;
e = d - a;
a = 10;
c = a + b;
b = 7;
MOSTRAR 'A:', a;
MOSTRAR 'B:', b;
MOSTRAR 'C:', c;
MOSTRAR 'D:', d;
MOSTRAR 'E:', e;
ACABA"""

    # Tokens de ejemplo (simulados)
    tokens_ejemplo = [
        'INICIA',
        'ENTERO', 'a', ',', 'b', ',', 'c', ',', 'd', ',', 'e', ';',
        'a', '=', '5', ';',
        'b', '=', 'a', ';',
        'c', '=', 'b', '+', '3', ';',
        'd', '=', 'c', '*', '2', ';',
        'b', '=', 'a', ';',
        'e', '=', 'd', '-', 'a', ';',
        'a', '=', '10', ';',
        'c', '=', 'a', '+', 'b', ';',
        'b', '=', '7', ';',
        'MOSTRAR', "'A:'", ',', 'a', ';',
        'MOSTRAR', "'B:'", ',', 'b', ';',
        'MOSTRAR', "'C:'", ',', 'c', ';',
        'MOSTRAR', "'D:'", ',', 'd', ';',
        'MOSTRAR', "'E:'", ',', 'e', ';',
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
        ('e', 'Identificador', 2), (';', 'Carácter', 2),
        ('a', 'Identificador', 3), ('=', 'Operador', 3), ('5', 'Número', 3), (';', 'Carácter', 3),
        ('b', 'Identificador', 4), ('=', 'Operador', 4), ('a', 'Identificador', 4), (';', 'Carácter', 4),
        ('c', 'Identificador', 5), ('=', 'Operador', 5), ('b', 'Identificador', 5), ('+', 'Operador', 5), ('3', 'Número', 5), (';', 'Carácter', 5),
        ('d', 'Identificador', 6), ('=', 'Operador', 6), ('c', 'Identificador', 6), ('*', 'Operador', 6), ('2', 'Número', 6), (';', 'Carácter', 6),
        ('b', 'Identificador', 7), ('=', 'Operador', 7), ('a', 'Identificador', 7), (';', 'Carácter', 7),
        ('e', 'Identificador', 8), ('=', 'Operador', 8), ('d', 'Identificador', 8), ('-', 'Operador', 8), ('a', 'Identificador', 8), (';', 'Carácter', 8),
        ('a', 'Identificador', 9), ('=', 'Operador', 9), ('10', 'Número', 9), (';', 'Carácter', 9),
        ('c', 'Identificador', 10), ('=', 'Operador', 10), ('a', 'Identificador', 10), ('+', 'Operador', 10), ('b', 'Identificador', 10), (';', 'Carácter', 10),
        ('b', 'Identificador', 11), ('=', 'Operador', 11), ('7', 'Número', 11), (';', 'Carácter', 11),
        ('MOSTRAR', 'Palabra Reservada', 12), ("'A:'", 'Cadena', 12), (',', 'Carácter', 12), ('a', 'Identificador', 12), (';', 'Carácter', 12),
        ('MOSTRAR', 'Palabra Reservada', 13), ("'B:'", 'Cadena', 13), (',', 'Carácter', 13), ('b', 'Identificador', 13), (';', 'Carácter', 13),
        ('MOSTRAR', 'Palabra Reservada', 14), ("'C:'", 'Cadena', 14), (',', 'Carácter', 14), ('c', 'Identificador', 14), (';', 'Carácter', 14),
        ('MOSTRAR', 'Palabra Reservada', 15), ("'D:'", 'Cadena', 15), (',', 'Carácter', 15), ('d', 'Identificador', 15), (';', 'Carácter', 15),
        ('MOSTRAR', 'Palabra Reservada', 16), ("'E:'", 'Cadena', 16), (',', 'Carácter', 16), ('e', 'Identificador', 16), (';', 'Carácter', 16),
        ('ACABA', 'Palabra Reservada', 17)
    ]

    print("=== PRUEBA DE OPTIMIZACIÓN PROPAGACIÓN DE COPIAS ===")
    print("Código original:")
    print(codigo_ejemplo)
    print("\nTokens originales:")
    print(tokens_ejemplo)
    
    # Crear la ventana principal de tkinter para que funcionen las ventanas emergentes
    root = tk.Tk()
    root.withdraw()  # Ocultar la ventana principal
    
    # Ejecutar optimización de propagación de copias
    print("\nProbando Propagación de Copias:")
    optimizador = OptimizadorPropagacionCopias(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()





# Ejemplo de uso y prueba
if __name__ == "__main__":
    # Código de ejemplo para probar PRECÁLCULO DE EXPRESIONES CONSTANTES
    codigo_ejemplo = """INICIA
ENTERO a, b, c, d, e, f, g, h;
a = 2 + 3;
b = a;
c = b * 3;
d = c + b * 3;
e = 10;
f = e;
g = b * 3 + 2 * 5;
h = g * 3;
a = h;
MOSTRAR 'Resultado:', a;
ACABA"""

    # Tokens de ejemplo (simulados)
    tokens_ejemplo = [
        'INICIA', 'ENTERO', 'a', ',', 'b', ',', 'c', ',', 'd', ',', 'e', ',', 'f', ',', 'g', ',', 'h', ';',
        'a', '=', '2', '+', '3', ';',
        'b', '=', 'a', ';',
        'c', '=', 'b', '*', '3', ';',
        'd', '=', 'c', '+', 'b', '*', '3', ';',
        'e', '=', '10', ';',
        'f', '=', 'e', ';',
        'g', '=', 'b', '*', '3', '+', '2', '*', '5', ';',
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
        ('c', 'Identificador', 5), ('=', 'Operador', 5), ('b', 'Identificador', 5), ('*', 'Operador', 5), ('3', 'Número', 5), (';', 'Carácter', 5),
        ('d', 'Identificador', 6), ('=', 'Operador', 6), ('c', 'Identificador', 6), ('+', 'Operador', 6), ('b', 'Identificador', 6), ('*', 'Operador', 6), ('3', 'Número', 6), (';', 'Carácter', 6),
        ('e', 'Identificador', 7), ('=', 'Operador', 7), ('10', 'Número', 7), (';', 'Carácter', 7),
        ('f', 'Identificador', 8), ('=', 'Operador', 8), ('e', 'Identificador', 8), (';', 'Carácter', 8),
        ('g', 'Identificador', 9), ('=', 'Operador', 9), ('b', 'Identificador', 9), ('*', 'Operador', 9), ('3', 'Número', 9), ('+', 'Operador', 9), ('2', 'Número', 9), ('*', 'Operador', 9), ('5', 'Número', 9), (';', 'Carácter', 9),
        ('h', 'Identificador', 10), ('=', 'Operador', 10), ('g', 'Identificador', 10), ('*', 'Operador', 10), ('3', 'Número', 10), (';', 'Carácter', 10),
        ('a', 'Identificador', 11), ('=', 'Operador', 11), ('h', 'Identificador', 11), (';', 'Carácter', 11),
        ('MOSTRAR', 'Palabra Reservada', 12), ("'Resultado:'", 'Cadena', 12), (',', 'Carácter', 12), ('a', 'Identificador', 12), (';', 'Carácter', 12),
        ('ACABA', 'Palabra Reservada', 13)
    ]

    print("=== PRUEBA DE OPTIMIZACIÓN PRECÁLCULO DE EXPRESIONES CONSTANTES ===")
    print("Código original:")
    print(codigo_ejemplo)
    print("\nTokens originales:")
    print(tokens_ejemplo)
    
    # Crear la ventana principal de tkinter para que funcionen las ventanas emergentes
    root = tk.Tk()
    root.withdraw()  # Ocultar la ventana principal
    
    # Ejecutar optimización de precálculo de constantes
    print("\nProbando Precálculo de Expresiones Constantes:")
    optimizador = OptimizadorPrecalculoExpresiones(codigo_ejemplo, tokens_ejemplo, tokens_tipo_ejemplo)
    
    # Mostrar resultados en consola
    print("\n=== RESULTADOS ===")
    print("Código optimizado:")
    print(optimizador.obtener_codigo_optimizado())
    print("\nTokens optimizados:")
    print(optimizador.obtener_tokens_optimizados())
    
    # Iniciar el loop de tkinter para mostrar ventanas
    root.mainloop()
