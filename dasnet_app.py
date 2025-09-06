# generic_app.py - Aplicación de Escritorio Genérica con Tkinter
# Este script crea una interfaz gráfica para navegar, visualizar y guardar
# el contenido de archivos de texto estructurados.

import tkinter as tk
from tkinter import PhotoImage, filedialog, messagebox
import os
from PIL import Image, ImageTk
import subprocess
import re

# Importa las configuraciones desde un archivo genérico
from config import (
    COLORS, ICON_PATH, WELCOME_IMG_PATH, LOGO_IMG_PATH, BASE_DIR,
    FOLDER_PATTERN, FILE_PATTERN, DATA_BLOCK_PATTERN, PARAM_PATTERN
)

class AppReportViewer:
    """Clase principal para una aplicación de escritorio con navegación jerárquica."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Visualizador de Archivos")
        self.root.geometry("800x500")
        self.root.resizable(True, True)

        self._center_window(800, 500)
        self._setup_ui()
        self.show_main_folder_list()
        
        self.current_folder_path = None
        self.current_file_name = None
        
    def _center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        center_x = int(screen_width / 2 - width / 2)
        center_y = int(screen_height / 2 - height / 2)
        self.root.geometry(f"{width}x{height}+{center_x}+{center_y}")

    def _setup_ui(self):
        self.root.attributes("-topmost", True)
        if os.path.exists(ICON_PATH):
            self.root.iconbitmap(ICON_PATH)
        
        self.root.configure(bg=COLORS["P_color_fondo"])
        
        main_frame = tk.Frame(self.root, bg=COLORS["P_color_fondo"])
        main_frame.pack(expand=True, fill="both")
        
        logo_frame = tk.Frame(main_frame, bg=COLORS["P_color_fondo"])
        logo_frame.pack(side="bottom", anchor="e", padx=10, pady=(0, 10))
        self._load_logo(logo_frame)

        self.button_frame = self._create_button_panel(main_frame)
        self.content_frame = self._create_content_panel(main_frame)
    
    def _on_frame_configure(self, event):
        bbox = self.canvas.bbox("all")
        self.canvas.configure(scrollregion=(0, 0, bbox[2], bbox[3]))
    
    def _on_canvas_configure(self, event):
        self.canvas.itemconfigure(self.window_id, width=event.width)
        self._adjust_button_wraplength()
    
    def _adjust_button_wraplength(self):
        if self.scrollable_frame.winfo_width() > 0:
            new_wraplength = self.scrollable_frame.winfo_width() - 40
            for child in self.scrollable_frame.winfo_children():
                if isinstance(child, tk.Button):
                    child.configure(wraplength=new_wraplength)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _create_button_panel(self, parent_frame):
        button_frame = tk.Frame(parent_frame, bg=COLORS["P_color_fondo"])
        button_frame.pack(side="left", fill="both", padx=(18, 5), pady=8, anchor="n")
        
        canvas_container = tk.Frame(button_frame, bg=COLORS["P_color_fondo"])
        canvas_container.pack(expand=True, fill="both")

        self.canvas = tk.Canvas(canvas_container, bg=COLORS["P_color_fondo"], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_container, orient="vertical", command=self.canvas.yview)
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        self.scrollable_frame = tk.Frame(self.canvas, bg=COLORS["P_color_fondo"])
        self.scrollable_frame.bind("<Configure>", self._on_frame_configure)
        
        self.window_id = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", self._on_mousewheel)
        
        return button_frame

    def _create_content_panel(self, parent_frame):
        content_frame = tk.Frame(parent_frame, bg=COLORS["P_color_fondo"])
        content_frame.pack(side="right", expand=True, fill="both", padx=(5, 18), pady=(20, 12))

        self.data_frame = tk.Frame(content_frame, bg="white")
        
        button_container = tk.Frame(self.data_frame, bg="white")
        button_container.pack(side="top", fill="x", padx=5, pady=10)

        self._create_styled_button(button_container, "Guardar Archivo", self.save_file, side="right", padx=(5, 0))
        self.back_button_data = self._create_styled_button(button_container, "← Regresar", None, side="right", padx=(0,5))
        
        self.data_scrollbar = tk.Scrollbar(self.data_frame)
        self.data_scrollbar.pack(side="right", fill="y")
        
        self.text_widget = tk.Text(self.data_frame, wrap="word", yscrollcommand=self.data_scrollbar.set,
                                 bg="white", fg=COLORS["text_dark"], font=("Consolas", 11),
                                 relief="flat", bd=0, padx=10, pady=10)
        self.text_widget.pack(expand=True, fill="both")
        self.data_scrollbar.config(command=self.text_widget.yview)
        self.text_widget.config(state=tk.DISABLED)
        
        self.text_widget.bind("<MouseWheel>", self._on_text_mousewheel)
        
        return content_frame
        
    def _on_text_mousewheel(self, event):
        self.text_widget.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _create_styled_button(self, parent, text, command, **pack_options):
        button = tk.Button(parent, text=text, command=command,
                         bg=COLORS["p_color_principal"], fg=COLORS["p_color_secundario"],
                         font=("Arial", 11), relief="flat", bd=0, padx=10, pady=5,
                         activebackground=COLORS["s_color_principal"],
                         activeforeground="white", highlightthickness=0)
        button.pack(**pack_options)
        return button

    def _create_dynamic_button(self, parent_frame, name, command, is_folder=False):
        icon = "📁" if is_folder else "📄"
        button_text = f"{icon} {name}"
        
        button = tk.Button(parent_frame, text=button_text,
                         command=command,
                         bg=COLORS["s_color_principal"], fg=COLORS["p_color_secundario"],
                         font=("Arial", 11), padx=15, pady=10,
                         relief="flat", bd=0,
                         activebackground=COLORS["p_color_principal"],
                         activeforeground="white",
                         anchor="w", justify="left", highlightthickness=0)
        
        button.pack(fill="x", pady=5)
        button.bind("<MouseWheel>", self._on_mousewheel)
        return button

    def _load_logo(self, parent_frame):
        try:
            original_image = Image.open(LOGO_IMG_PATH)
            max_logo_width = 120 
            w_percent = (max_logo_width / float(original_image.size[0]))
            h_size = int((float(original_image.size[1]) * float(w_percent)))
            resized_image = original_image.resize((max_logo_width, h_size), Image.Resampling.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(resized_image)
            
            logo_label = tk.Label(parent_frame, image=self.logo_img, bg=COLORS["P_color_fondo"])
            logo_label.pack(side="bottom", anchor="e", padx=0, pady=(10, 0))
        except Exception as e:
            print(f"Error al cargar/redimensionar la imagen del logo: {e}")
            error_label = tk.Label(parent_frame, text="Logo no disponible", bg=COLORS["P_color_fondo"], fg="red")
            error_label.pack(side="bottom", anchor="e", pady=10)

    def _clear_panel(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()

    def _find_folders(self, base_dir):
        if not os.path.exists(base_dir):
            return []
        
        folders = []
        try:
            for item in os.listdir(base_dir):
                full_path = os.path.join(base_dir, item)
                if os.path.isdir(full_path) and FOLDER_PATTERN.match(item):
                    folders.append({"name": item, "path": full_path})
        except Exception as e:
            messagebox.showerror("Error de Directorio", f"No se pudo acceder a la carpeta base:\n{e}")
        return folders

    def show_main_folder_list(self):
        self._clear_panel(self.scrollable_frame)
        self.data_frame.pack_forget()
        self.show_welcome_screen("Seleccione una carpeta para ver sus subarchivos.", show_back_button=False)
        
        # El usuario debe seleccionar la carpeta base al inicio o tener una predefinida genérica
        # Aquí se usa una ruta relativa para mayor portabilidad.
        base_dir = BASE_DIR
        folders = self._find_folders(base_dir)
        if not folders:
            label = tk.Label(self.scrollable_frame, text=f"No se encontraron carpetas con el patrón especificado en:\n{base_dir}",
                             bg=COLORS["P_color_fondo"], fg="red", font=("Arial", 10))
            label.pack(pady=20, padx=10)
        else:
            for folder in folders:
                self._create_dynamic_button(
                    self.scrollable_frame,
                    folder["name"],
                    lambda p=folder["path"]: self.show_file_list(p),
                    is_folder=True
                )
        self._adjust_button_wraplength()

    def show_file_list(self, folder_path):
        self._clear_panel(self.scrollable_frame)
        self.current_folder_path = folder_path
        self.data_frame.pack_forget()
        self.show_welcome_screen("Seleccione un archivo para ver sus detalles.")

        file_dir = os.path.join(folder_path, "Subfolder") # Cambiar el nombre de la subcarpeta
        if not os.path.exists(file_dir):
            label = tk.Label(self.scrollable_frame, text=f"La subcarpeta no existe para esta carpeta principal.",
                             bg=COLORS["P_color_fondo"], fg="red", font=("Arial", 10))
            label.pack(pady=20, padx=10)
            return

        files = []
        try:
            for filename in os.listdir(file_dir):
                match = FILE_PATTERN.match(filename)
                if match:
                    file_name = match.group(1)
                    full_path = os.path.join(file_dir, filename)
                    files.append((file_name, full_path))
        except Exception as e:
            messagebox.showerror("Error de Lectura", f"No se pudo leer la carpeta de archivos:\n{e}")
            return

        if not files:
            label = tk.Label(self.scrollable_frame, text="No se encontraron archivos con el patrón especificado.",
                             bg=COLORS["P_color_fondo"], font=("Arial", 10))
            label.pack(pady=20, padx=10)
        else:
            for name, path in sorted(files):
                self._create_dynamic_button(
                    self.scrollable_frame,
                    name,
                    lambda p=path: self.show_content(p)
                )
        self._adjust_button_wraplength()
        
    def _extract_file_data(self, file_path):
        try:
            filename = os.path.basename(file_path)
            match = FILE_PATTERN.match(filename)
            file_name = match.group(1) if match and match.group(1) else filename

            with open(file_path, 'r', encoding='utf-8') as f:
                file_content = f.read()

            data_block_match = DATA_BLOCK_PATTERN.search(file_content)
            
            results = []
            if not data_block_match:
                results.append("⚠️ No se encontró el bloque de datos en el archivo.")
            else:
                block_content = data_block_match.group(1)
                all_params = PARAM_PATTERN.findall(block_content)
                
                if not all_params:
                    results.append("No se encontraron parámetros con el formato de etiqueta y valor.")
                else:
                    max_name_length = max(len(name) for name, value in all_params)
                    for name, value in all_params:
                        results.append(f"{name:<{max_name_length}}   value = {value}")
            
            header = f"Parámetros del Archivo: {file_name}\n"
            header += "=" * (len(header) - 1) + "\n\n"
            content = header + "\n".join(results)
            return file_name, content

        except Exception as e:
            error_message = f"❌ Error al procesar el archivo:\n{e}"
            return None, error_message

    def show_content(self, file_path):
        self.welcome_frame.pack_forget()
        self.data_frame.pack(expand=True, fill="both")
        
        self.back_button_data.config(command=lambda: self.show_file_list(self.current_folder_path))
        
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete("1.0", tk.END)

        file_name, content = self._extract_file_data(file_path)
        self.current_file_name = file_name

        self.text_widget.insert(tk.END, content)
        self.text_widget.config(state=tk.DISABLED)

    def show_welcome_screen(self, text, show_back_button=True):
        self.data_frame.pack_forget()
        
        if hasattr(self, 'welcome_frame') and self.welcome_frame.winfo_exists():
            self.welcome_frame.destroy()

        self.welcome_frame = tk.Frame(self.content_frame, bg=COLORS["P_color_fondo"])
        self.welcome_frame.pack(expand=True, fill="both")

        welcome_label = tk.Label(self.welcome_frame, text=text, font=("Arial", 12, "bold"),
                                 bg=COLORS["P_color_fondo"], fg=COLORS["s_color_principal"])
        
        try:
            self.welcome_img = PhotoImage(file=WELCOME_IMG_PATH)
            welcome_img_label = tk.Label(self.welcome_frame, image=self.welcome_img, bg=COLORS["P_color_fondo"])
            welcome_img_label.pack(pady=(10, 10))
        except tk.TclError:
            welcome_img_label = tk.Label(self.welcome_frame, text="Imagen no disponible", bg=COLORS["P_color_fondo"], fg="red")
            welcome_img_label.pack()

        welcome_label.pack(pady=10)

        if show_back_button:
            self._create_styled_button(
                self.welcome_frame, "← Volver a Carpetas", self.show_main_folder_list,
                side="bottom", pady=(20, 0)
            )

    def save_file(self):
        content = self.text_widget.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Vacío", "No hay contenido para guardar.")
            return

        suggested_filename = f"{self.current_file_name}.txt" if self.current_file_name else ""
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")],
            title="Guardar Archivo Como",
            initialfile=suggested_filename
        )
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(content)
                messagebox.showinfo("Éxito", "El archivo se ha guardado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", f"Ocurrió un error al guardar el archivo:\n{e}")

# Este bloque de código asegura que la aplicación solo se ejecute cuando el script se corre directamente.
if __name__ == "__main__":
    root = tk.Tk()
    app = AppReportViewer(root)
    root.mainloop()