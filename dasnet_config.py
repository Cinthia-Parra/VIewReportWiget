# dasnet_config.py
# Este archivo centraliza las constantes de configuración de la aplicación Dasnet,
# incluyendo rutas, colores y expresiones regulares.

import os
import re

# --- Rutas y Configuración de Archivos ---
# Obtiene el directorio base del script para crear rutas relativas.
try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.path.abspath(".")

# Rutas completas a los archivos de recursos (ícono, imágenes).
ICON_PATH = os.path.join(BASE_DIR, "assets", "Dasnet_icon.ico")
WELCOME_IMG_PATH = os.path.join(BASE_DIR, "assets", "icono_ventana.png")
DASNET_IMG_PATH = os.path.join(BASE_DIR, "assets", "DasnetGroup_image.png")

# Ruta base donde se buscarán las carpetas de las máquinas.
MACHINES_BASE_DIR = r"C:\ASYS\NewAsysXMLBase"

# --- Paleta de Colores ---
# REQUISITO: El diccionario de colores se mantiene con los nombres originales.
COLORS = {
    "P_color_fondo": "#b0c5b0",
    "p_color_principal": "#2d6461",
    "p_color_secundario": "#def161",
    "s_color_principal": "#1b3b3a",
    "s_color_secundario": "#f9ffcf",
    "text_dark": "black"
}

# --- Expresiones Regulares ---
# Expresión para encontrar carpetas de máquinas que coincidan con el patrón INSIGNUM4000_*.
MACHINE_FOLDER_PATTERN = re.compile(r"INSIGNUM4000_.*")

# Expresión para encontrar archivos de reporte que cumplan el patrón "RAYLASE_1_<VARIANTE>_*.PARAMETERSET".
REPORT_FILE_PATTERN = re.compile(r"RAYLASE_1_(.*?)_(\d+)\.PARAMETERSET", re.IGNORECASE)

# Expresión para encontrar el bloque <DRAWOBJECT objecttype="DATAMATRIX">
DATAMATRIX_BLOCK_PATTERN = re.compile(r'<DRAWOBJECT objecttype="DATAMATRIX">(.*?)</DRAWOBJECT>', re.DOTALL | re.IGNORECASE)

# Expresión para encontrar todas las etiquetas de la forma <NOMBRE value="VALOR" />
PARAM_PATTERN = re.compile(r'<(\w+)\s+value="([^"]+)"\s*/>', re.DOTALL | re.IGNORECASE)
