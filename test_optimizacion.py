"""
Script de prueba para la optimización por ciclos
"""
import tkinter as tk
from optimizacion_ciclo import OptimizadorCiclo

# Código de prueba con múltiples optimizaciones posibles
codigo_prueba = """INICIA
ENTERO a , b , c , d , e , f ;
a = 5 ;
b = a ;
c = b * 1 ;
d = c + 0 ;
e = 3 + 2 ;
f = d * 2 ;
ACABA"""

# Tokens de prueba (simulados)
tokens_prueba = [
    "INICIA", "ENTERO", "a", ",", "b", ",", "c", ",", "d", ",", "e", ",", "f", ";",
    "a", "=", "5", ";",
    "b", "=", "a", ";",
    "c", "=", "b", "*", "1", ";",
    "d", "=", "c", "+", "0", ";",
    "e", "=", "3", "+", "2", ";",
    "f", "=", "d", "*", "2", ";",
    "ACABA"
]

# Tokens tipo de prueba (simulados)
tokens_tipo_prueba = [
    ("INICIA", "Palabra Reservada", 1),
    ("ENTERO", "Palabra Reservada", 2),
    ("a", "Identificador", 2),
    (",", "Coma", 2),
    ("b", "Identificador", 2),
    (",", "Coma", 2),
    ("c", "Identificador", 2),
    (",", "Coma", 2),
    ("d", "Identificador", 2),
    (",", "Coma", 2),
    ("e", "Identificador", 2),
    (",", "Coma", 2),
    ("f", "Identificador", 2),
    (";", "Punto y Coma", 2),
    ("a", "Identificador", 3),
    ("=", "Operador de Asignación", 3),
    ("5", "Número", 3),
    (";", "Punto y Coma", 3),
    ("b", "Identificador", 4),
    ("=", "Operador de Asignación", 4),
    ("a", "Identificador", 4),
    (";", "Punto y Coma", 4),
    ("c", "Identificador", 5),
    ("=", "Operador de Asignación", 5),
    ("b", "Identificador", 5),
    ("*", "Operador Aritmético", 5),
    ("1", "Número", 5),
    (";", "Punto y Coma", 5),
    ("d", "Identificador", 6),
    ("=", "Operador de Asignación", 6),
    ("c", "Identificador", 6),
    ("+", "Operador Aritmético", 6),
    ("0", "Número", 6),
    (";", "Punto y Coma", 6),
    ("e", "Identificador", 7),
    ("=", "Operador de Asignación", 7),
    ("3", "Número", 7),
    ("+", "Operador Aritmético", 7),
    ("2", "Número", 7),
    (";", "Punto y Coma", 7),
    ("f", "Identificador", 8),
    ("=", "Operador de Asignación", 8),
    ("d", "Identificador", 8),
    ("*", "Operador Aritmético", 8),
    ("2", "Número", 8),
    (";", "Punto y Coma", 8),
    ("ACABA", "Palabra Reservada", 9),
]

def main():
    """Función principal de prueba"""
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana principal
    
    print("="*80)
    print("PRUEBA DE OPTIMIZACIÓN POR CICLOS")
    print("="*80)
    print(f"\nCódigo original:\n{codigo_prueba}")
    print(f"\nTokens originales: {len(tokens_prueba)}")
    
    try:
        # Crear optimizador con 10 ciclos
        optimizador = OptimizadorCiclo(
            codigo_prueba,
            tokens_prueba,
            tokens_tipo_prueba,
            num_ciclos=10
        )
        
        print("\n" + "="*80)
        print("✅ PRUEBA COMPLETADA EXITOSAMENTE")
        print("="*80)
        print(f"\nCódigo optimizado:\n{optimizador.obtener_codigo_optimizado()}")
        print(f"\nTokens finales: {len(optimizador.obtener_tokens_optimizados())}")
        print(f"Reducción: {len(tokens_prueba) - len(optimizador.obtener_tokens_optimizados())} tokens")
        
        # Mantener la aplicación abierta para ver la ventana
        root.mainloop()
        
    except Exception as e:
        import traceback
        print("\n" + "="*80)
        print("❌ ERROR EN LA PRUEBA")
        print("="*80)
        print(f"Error: {str(e)}")
        print(f"\nTraceback completo:\n{traceback.format_exc()}")

if __name__ == "__main__":
    main()
