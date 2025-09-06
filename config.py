# config.py - Configuración de la Aplicación Genérica
# Centraliza las constantes para facilitar la adaptación.

import os
import re

# --- Rutas y Configuración de Archivos ---
# Obtiene el directorio base del script para crear rutas relativas.
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.path.abspath(".")

# Rutas completas a los archivos de recursos genéricos.
ICON_PATH = os.path.join(BASE_DIR, "assets", "icon.ico")
WELCOME_IMG_PATH = os.path.join(BASE_DIR, "assets", "icono_ventanaa.png")
LOGO_IMG_PATH = os.path.join(BASE_DIR, "assets", "logo.png")

# Ruta base donde se buscarán las carpetas de datos.
# Puedes cambiar esto a una ruta fija o pedir al usuario que la seleccione.
# Por ejemplo: 'C:\\Datos_Genericos'
# En este caso, se usa una ruta relativa para mayor portabilidad.
# Se asume que hay una carpeta de datos dentro del mismo directorio del script.
DATA_BASE_DIR = os.path.join(BASE_DIR, "data")


# --- Paleta de Colores ---
COLORS = {
    "P_color_fondo": "#b0c5b0",
    "p_color_principal": "#2d6461",
    "p_color_secundario": "#c1e9e4",
    "s_color_principal": "#1b3b3a",
    "s_color_secundario": "#f9ffcf",
    "text_dark": "black"
}

# --- Expresiones Regulares ---
# Expresión para encontrar carpetas. Se usa un patrón más genérico.
FOLDER_PATTERN = re.compile(r".*")

# Expresión para encontrar archivos de datos.
# Ej. 'datos_2024-01-01.xml', 'config_01.dat'
FILE_PATTERN = re.compile(r"^(.*?)(\.\w+)$", re.IGNORECASE)

# Expresión para encontrar un bloque de datos dentro del archivo.
DATA_BLOCK_PATTERN = re.compile(r'<DATA_BLOCK>(.*?)</DATA_BLOCK>', re.DOTALL | re.IGNORECASE)

# Expresión para encontrar todas las etiquetas de la forma <NOMBRE valor="VALOR" />
PARAM_PATTERN = re.compile(r'<(\w+)\s+value="([^"]+)"\s*/>', re.DOTALL | re.IGNORECASE)