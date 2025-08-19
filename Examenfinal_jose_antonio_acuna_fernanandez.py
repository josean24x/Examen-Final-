import json
import math
import pyodbc
from abc import ABC, abstractmethod

# Clase abstracta base para procesamiento de texto
class ProcesadorTexto(ABC):
    @abstractmethod
    def procesar(self, texto):
        pass

    @abstractmethod
    def get_nombre_proceso(self):
        pass

# Clases concretas para cada tipo de procesamiento
class LimpiadorEspacios(ProcesadorTexto):
    def procesar(self, texto):
        return texto.strip()

    def get_nombre_proceso(self):
        return "strip()"

class ReemplazadorGuiones(ProcesadorTexto):
    def procesar(self, texto):
        return texto.replace("-", " ")

    def get_nombre_proceso(self):
        return "replace()"

class LimpiadorCaracteres(ProcesadorTexto):
    def procesar(self, texto):
        # Elimina caracteres especiales tanto al inicio como al final
        caracteres_especiales = "*.$#@&"
        texto = texto.strip(caracteres_especiales)
        return texto

    def get_nombre_proceso(self):
        return "strip() para caracteres especiales"

# Clase base para manejo de archivos
class ManejadorArchivos(ABC):
    @abstractmethod
    def leer_archivo(self):
        pass

class LectorJSON(ManejadorArchivos):
    def __init__(self):
        self.__archivo_json = "estudiantes.json"
        self.__datos = None

    def leer_archivo(self):
        """Lee el archivo JSON y carga los datos"""
        try:
            with open(self.__archivo_json, 'r', encoding='utf-8') as archivo:
                self.__datos = json.load(archivo)
            return True
        except FileNotFoundError:
            print("Error: No se encontró el archivo JSON")
            return False

    def mostrar_todos_estudiantes(self):
        """Muestra toda la información de los estudiantes"""
        try:
            if self.__datos:
                for estudiante in self.__datos["estudiantes"]:
                    print("\nInformación del estudiante:")
                    print(f"Nombre: {estudiante['nombre']}")
                    print(f"Apellido: {estudiante['apellido']}")
                    print(f"Base de datos: {estudiante['bd']}")
                    print(f"Consecutivo: {estudiante['consecutivo']}")
                    print("-" * 30)
        except Exception as e:
            print(f"Error al mostrar estudiantes: {e}")

    def buscar_estudiante(self, nombre_buscar):
        """Busca un estudiante por nombre y retorna su información"""
        try:
            # Convertir el nombre de búsqueda al formato exacto del JSON
            nombre_buscar = nombre_buscar.upper()
            # Primero separamos el nombre en partes
            partes = nombre_buscar.split()
            # Convertimos cada parte por separado
            nombre_convertido = []
            for parte in partes:
                parte = parte.replace('O', '0')\
                            .replace('E', '3')\
                            .replace('I', '1')\
                            .replace('A', 'A')  # Ya no convertimos A a @
                nombre_convertido.append(parte)
            
            # Unimos las partes con espacio como está en el JSON
            nombre_buscar = ' '.join(nombre_convertido)
            print(f"Buscando: {nombre_buscar}")

            for estudiante in self.__datos["estudiantes"]:
                nombre_actual = estudiante["nombre"].strip()
                print(f"Comparando con: {nombre_actual}")
                
                if nombre_actual == nombre_buscar:
                    print("¡Encontrado!")
                    return Estudiante(
                        estudiante["nombre"],
                        estudiante["apellido"],
                        estudiante["consecutivo"]
                    )
            return None
        except Exception as e:
            print(f"Error al buscar estudiante: {e}")
            return None

# Clase para representar un estudiante
class Estudiante:
    def __init__(self, nombre, apellido, consecutivo):
        self.__nombre = nombre
        self.__apellido = apellido
        self.__consecutivo = consecutivo

    @property
    def consecutivo(self):
        return self.__consecutivo

    def __str__(self):
        return f"{self.__nombre} {self.__apellido}"

# Clase para manejar conexión a base de datos
class ConexionBD:
    def __init__(self):
        self.__conexion = None

    def conectar(self):
        try:
            self.__conexion = pyodbc.connect(
                'DRIVER={SQL Server};'
                r'SERVER=SJO-5CG427530D\SQLEXPRESS;'
                'DATABASE=ExamenFinal;'
                'Trusted_Connection=yes;'
            )
            return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False

    def obtener_mensaje(self, id_mensaje):
        if not self.__conexion:
            return None
        
        try:
            cursor = self.__conexion.cursor()
            cursor.execute(f"SELECT mensaje FROM estudiante WHERE id = {id_mensaje}")
            return cursor.fetchone()[0]
        except Exception as e:
            print(f"Error al obtener mensaje: {e}")
            return None

    def cerrar(self):
        if self.__conexion:
            self.__conexion.close()

# Clase principal para la misión
class Mision:
    def __init__(self, frase):
        self.__frase = frase
        self.__procesadores = [
            LimpiadorEspacios(),
            ReemplazadorGuiones(),
            LimpiadorCaracteres()
        ]
        self.__funciones_usadas = []

    def ejecutar_misiones(self):
        """Ejecuta todas las misiones en orden"""
        try:
            for procesador in self.__procesadores:
                self.__frase = procesador.procesar(self.__frase)
                self.__funciones_usadas.append(procesador.get_nombre_proceso())
            return True
        except Exception as e:
            print(f"Error al ejecutar misiones: {e}")
            return False

    @property
    def frase_final(self):
        return self.__frase

    @property
    def funciones_usadas(self):
        return self.__funciones_usadas

def main():
    # Crear instancia del lector JSON
    lector = LectorJSON()
    
    # Leer archivo JSON
    if not lector.leer_archivo():
        return

    # Buscar estudiante
    nombre_buscar = input("Ingrese su nombre para buscar: ")
    estudiante = lector.buscar_estudiante(nombre_buscar)
    
    if estudiante:
        # Calcular valor para búsqueda en BD
        valor_busqueda = (estudiante.consecutivo % 42) + 1
        
        # Conectar a la base de datos
        bd = ConexionBD()
        if bd.conectar():
            mensaje = bd.obtener_mensaje(valor_busqueda)
            
            if mensaje:
                # Crear y ejecutar misión
                mision = Mision(mensaje)
                if mision.ejecutar_misiones():
                    print("\nResultados:")
                    print(f"Frase original: {mensaje}")
                    print(f"Frase procesada: {mision.frase_final}")
                    print("Funciones utilizadas:", ", ".join(mision.funciones_usadas))
            
            bd.cerrar()
    else:
        print("Estudiante no encontrado")

if __name__ == "__main__":
    main()
