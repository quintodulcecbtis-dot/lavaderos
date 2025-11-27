import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import sys

class LavanderosWebApp:
    def __init__(self, root):
        self.root = root
        root.title("Lavandería Lavanderos - Sistema de Gestión (PROVEEDOR DE INSUMOS)")
        root.geometry("1000x800")
        
        # --- DATOS DE USUARIOS ---
        self.users = {
            "proveedor": {"password": "123", "role": "Proveedor Principal"} 
        }
        
        # --- VARIABLES DE ESTADO Y COLORES ---
        self.user_logged_in = False
        self.user_role = "" 
        self.nav_visible = True
        
        self.COLOR_FONDO_PRINCIPAL = "#E1F5FE"
        self.COLOR_AZUL_BOTON = "#1E88E5"
        self.COLOR_HEADER = "#091A6F"
        self.COLOR_NAV_BUTTON = "#5B92E5"
        self.COLOR_FOOTER = "#091A6F"
        self.root.configure(bg=self.COLOR_FONDO_PRINCIPAL)

        # --- [MODIFICADO] CARGA CENTRALIZADA DE IMÁGENES (Según tu solicitud) ---
        # Carga las imágenes con los nombres que especificaste
        self.imgTk_logo = self._load_image("lavanderia.png", (70, 70))
        self.imgTk_login = self._load_image("lavanderia.png", (120, 120))
        self.imgTk_register = self._load_image("producto.png", (120, 120))
        self.imgTk_perfil = self._load_image("hola.png", (150, 150))
        self.imgTk_inicio = self._load_image("proveedor.png", (250, 250))
        self.imgTk_productos = self._load_image("productos.png", (200, 200))
        self.imgTk_ordenes = self._load_image("producto.png", (200, 200)) # Re-usa producto.png
        self.imgTk_contacto = self._load_image("contacto.png", (150, 150))


        # --- ESTILOS (ttk) ---
        self.style = ttk.Style()
        self.style.configure("Content.TFrame", background=self.COLOR_FONDO_PRINCIPAL) 
        self.style.configure("TLabel", background=self.COLOR_FONDO_PRINCIPAL, foreground="black", font=('Arial', 12))
        self.style.configure("Header.TFrame", background=self.COLOR_HEADER)
        self.style.configure("Header.TLabel", background=self.COLOR_HEADER, foreground="white", font=('Arial', 28, 'bold'))
        self.style.configure("Nav.TButton", background=self.COLOR_NAV_BUTTON, foreground="#003366", font=('Arial', 12, 'bold'), padding=[20, 10, 20, 10], relief="flat")
        self.style.map("Nav.TButton", background=[('active', '#3A77C8')]) 
        self.style.configure("TButton", background=self.COLOR_AZUL_BOTON, foreground="white", font=('Arial', 12, 'bold'), padding=10)
        self.style.map("TButton", background=[('active', '#1565C0')]) 
        self.style.configure("Footer.TFrame", background=self.COLOR_FOOTER)
        self.style.configure("Footer.TLabel", background=self.COLOR_FOOTER, foreground="white", font=('Arial', 10))

        # --- ESTRUCTURA UI ---
        
        # 1. HEADER
        self.header_frame = ttk.Frame(root, style="Header.TFrame")
        self.header_frame.pack(fill="x", pady=0)
        self.header_frame.grid_columnconfigure(0, weight=0); self.header_frame.grid_columnconfigure(1, weight=3); self.header_frame.grid_columnconfigure(2, weight=1) 
        
        # [MODIFICADO] Manejo del Logo con el nuevo fallback
        self.logo_label = self._create_image_label(self.header_frame, self.imgTk_logo, "lavanderia.png", (70, 70), bg=self.COLOR_HEADER)
        self.logo_label.grid(row=0, column=0, padx=20, pady=5, sticky="nsw")
        
        ttk.Label(self.header_frame, text="LAVANDERÍA LAVANDEROS (PROVEEDOR DE INSUMOS)", style="Header.TLabel").grid(row=0, column=1, padx=20, pady=15, sticky="w", columnspan=2)
        
        self.social_frame = ttk.Frame(self.header_frame, style="Header.TFrame")
        self.social_frame.grid(row=0, column=2, padx=10, pady=15, sticky="nse") 
        
        self.login_status_label = ttk.Label(self.social_frame, text="", background=self.COLOR_HEADER, foreground="white", font=('Arial', 10, 'bold'))
        self.login_status_label.pack(side="top", pady=(0, 5))

        self.menu_button = ttk.Button(self.header_frame, text="☰ Menú", command=self.toggle_nav, style="Nav.TButton")
        self.menu_button.grid(row=1, column=0, padx=(10, 0), pady=5, sticky="nsw")
        
        # 2. NAV (Menú de Navegación)
        self.nav_frame = ttk.Frame(root, style="Nav.TFrame", height=60)
        self.nav_frame.pack(fill="x")
        self.nav_buttons_frame = ttk.Frame(self.nav_frame, style="Nav.TFrame")
        self.nav_buttons_frame.pack(pady=5)
        
        self.create_nav_button(self.nav_buttons_frame, "Inicio", self.show_inicio, side="left")
        self.create_nav_button(self.nav_buttons_frame, "Productos", self.show_productos, side="left")
        self.create_nav_button(self.nav_buttons_frame, "Órdenes de Productos", self.show_ordenes, side="left")
        self.create_nav_button(self.nav_buttons_frame, "Contacto (Lavandería)", self.show_contacto, side="left")
        self.update_nav_buttons()
        
        # 3. CONTENT (Contenido Principal)
        self.content_frame = ttk.Frame(root, padding=40, style="Content.TFrame") 
        self.content_frame.pack(expand=True, fill="both")

        # 4. FOOTER (Pie de Página)
        self.footer_frame = ttk.Frame(root, style="Footer.TFrame")
        self.footer_frame.pack(fill="x")
        ttk.Label(self.footer_frame, text="© 2025 Lavandería Lavanderos | Sistema de Gestión de Proveedores v1.0", style="Footer.TLabel").pack(pady=5)
        
        # Variables de Login/Registro
        self.username = tk.StringVar(); self.password = tk.StringVar()
        
        # Variables de Registro
        self.reg_username = tk.StringVar()
        self.reg_password = tk.StringVar()
        self.reg_confirm_password = tk.StringVar()
        self.reg_role = tk.StringVar(value="Proveedor Agregado") 
        self.reg_nombre_completo = tk.StringVar()
        self.reg_empresa = tk.StringVar()
        
        # DATOS DE PERFIL PROVEEDOR
        self.profile_data = {
            "Proveedor Principal": {
                "Empresa": "Lavanderia Lavanderos",
                "Contacto": "Dulce Renata (Gerente de Ventas)",
                "Email": "proveedor@lavandamágica.com",
                "Teléfono": "55 8765 4321",
                "Próxima Entrega": "2025-12-15 (500L Detergente Concentrado y 200kg Cloro)"
            }
        }
        
        self.show_login()

    # --- Métodos de Ayuda para Imágenes ---
    def _load_image(self, filename, size=(150, 150)):
        """Carga una imagen y la devuelve como objeto ImageTk.PhotoImage"""
        try:
            if getattr(sys, 'frozen', False):
                application_path = sys._MEIPASS
            else:
                application_path = os.path.dirname(os.path.abspath(__file__))
            
            image_path = os.path.join(application_path, filename)
            img = Image.open(image_path).resize(size)
            return ImageTk.PhotoImage(img)
        except Exception as e:
            # print(f"Error loading image {filename}: {e}") # Descomentar para depurar
            return None 

    def _create_image_label(self, parent, image_tk, fallback_text, size=(150, 150), bg=None):
        """Crea un tk.Label con la imagen o un texto de reemplazo si falla."""
        if bg is None:
            bg = self.COLOR_FONDO_PRINCIPAL

        if image_tk:
            img_label = tk.Label(parent, image=image_tk, bg=bg)
        else:
            # Crea un placeholder estilizado
            w = max(15, size[0] // 10) # Ancho aprox en caracteres
            h = max(4, size[1] // 25) # Alto aprox en líneas
            # [MODIFICADO] Muestra el nombre de archivo (fallback_text)
            img_label = tk.Label(parent, 
                                 text=f"🖼️\nFalta: {fallback_text}\n({size[0]}x{size[1]})", 
                                 font=('Arial', 9, 'italic'), 
                                 bg="#d0e0e0", fg="#333", 
                                 relief="solid", borderwidth=1, 
                                 width=w, height=h,
                                 justify="center")
        return img_label

    # --- Métodos de Utilidad (Originales) ---
    def create_nav_button(self, parent, text, command, side="left"):
        btn = ttk.Button(parent, text=text, command=command, style="Nav.TButton")
        btn.pack(side=side, padx=10, pady=10) 
        return btn
        
    def toggle_nav(self):
        if self.nav_visible:
            self.nav_frame.pack_forget()
            self.menu_button.config(text="☰ Menú (Mostrar)")
        else:
            self.nav_frame.pack(before=self.content_frame, fill="x")
            self.menu_button.config(text="☰ Menú (Ocultar)")
        self.nav_visible = not self.nav_visible
        
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def update_content_label(self, text, font=('Arial', 14)):
        self.clear_content()
        center_frame = ttk.Frame(self.content_frame, style="Content.TFrame")
        center_frame.pack(expand=True)
        new_label = tk.Label(center_frame, text=text, font=font, background=self.COLOR_FONDO_PRINCIPAL, foreground="black", wraplength=700, justify="center")
        new_label.pack(pady=50, padx=20) 
        
    def update_nav_buttons(self):
        for widget in self.social_frame.winfo_children():
            if isinstance(widget, ttk.Button): 
                widget.destroy()
        
        self.login_status_label.pack_forget()
        self.login_status_label.pack(side="top", pady=(0, 5))

        if self.user_logged_in:
            role_display = self.user_role if self.user_role != "Proveedor Agregado" else "Proveedor Secundario"
            self.login_status_label.config(text=f"Bienvenido, {role_display}")
            btn_perfil = ttk.Button(self.social_frame, text=f"👤 {role_display}", command=self.show_perfil_rol, style="Nav.TButton")
            btn_perfil.pack(side="left", padx=5)
            btn_logout = ttk.Button(self.social_frame, text="❌ Salir", command=self.logout, style="Nav.TButton")
            btn_logout.pack(side="left", padx=5)
        else:
            self.login_status_label.config(text="CONÉCTATE")
            btn_login = ttk.Button(self.social_frame, text="🔑 Login", command=self.show_login, style="Nav.TButton")
            btn_login.pack(side="left", padx=5)

    # --- [MODIFICADO] Funciones de Autenticación y Perfil (CON IMÁGENES) ---
    def show_login(self):
        self.clear_content()
        ttk.Label(self.content_frame, text="🔑 Iniciar Sesión de Proveedor", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(20, 10))
        
        # [MODIFICADO] Añadir imagen de login (lavanderia.png)
        img_label = self._create_image_label(self.content_frame, self.imgTk_login, "lavanderia.png", (120, 120))
        img_label.pack(pady=10)
        
        login_frame = ttk.Frame(self.content_frame, style="Content.TFrame", padding=20)
        login_frame.pack(pady=10)
        
        ttk.Label(login_frame, text="Usuario:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=1, column=0, sticky="e", padx=5, pady=10)
        ttk.Entry(login_frame, textvariable=self.username, width=30).grid(row=1, column=1, sticky="w", padx=5, pady=10)
        ttk.Label(login_frame, text="Contraseña:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=2, column=0, sticky="e", padx=5, pady=10)
        ttk.Entry(login_frame, textvariable=self.password, show="*", width=30).grid(row=2, column=1, sticky="w", padx=5, pady=10)
        
        ttk.Button(login_frame, text="Ingresar", command=self.attempt_login).grid(row=3, column=0, columnspan=2, pady=(20, 10))
        ttk.Label(login_frame, text="¿Eres un nuevo contacto?", background=self.COLOR_FONDO_PRINCIPAL).grid(row=4, column=0, columnspan=2, pady=(10, 5))
        ttk.Button(login_frame, text="✍️ Crear Cuenta", command=self.show_register).grid(row=5, column=0, columnspan=2, pady=(5, 10))


    def attempt_login(self):
        user = self.username.get()
        pwd = self.password.get()
        
        if user in self.users and self.users[user]["password"] == pwd:
            self.user_logged_in = True
            self.user_role = self.users[user]["role"] 
            self.update_nav_buttons()
            self.show_perfil_rol() 
            messagebox.showinfo("Éxito", f"Bienvenido, {self.user_role}.")
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")
            self.password.set("")

    def show_register(self):
        self.clear_content()
        ttk.Label(self.content_frame, text="✍️ Formulario de Registro de Proveedor Secundario", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(20, 10))
        
        # [MODIFICADO] Añadir imagen de registro (producto.png)
        img_label = self._create_image_label(self.content_frame, self.imgTk_register, "producto.png", (120, 120))
        img_label.pack(pady=10)
        
        register_frame = ttk.Frame(self.content_frame, style="Content.TFrame", padding=20)
        register_frame.pack(pady=5)
        
        r = 0
        ttk.Label(register_frame, text="*Usuario (Login):", background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="e", padx=5, pady=5); 
        ttk.Entry(register_frame, textvariable=self.reg_username, width=30).grid(row=r, column=1, sticky="w", padx=5, pady=5); r += 1
        ttk.Label(register_frame, text="*Contraseña:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="e", padx=5, pady=5); 
        ttk.Entry(register_frame, textvariable=self.reg_password, show="*", width=30).grid(row=r, column=1, sticky="w", padx=5, pady=5); r += 1
        ttk.Label(register_frame, text="*Confirmar Contraseña:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="e", padx=5, pady=5); 
        ttk.Entry(register_frame, textvariable=self.reg_confirm_password, show="*", width=30).grid(row=r, column=1, sticky="w", padx=5, pady=5); r += 1
        ttk.Label(register_frame, text="Nombre Completo:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="e", padx=5, pady=5); 
        ttk.Entry(register_frame, textvariable=self.reg_nombre_completo, width=30).grid(row=r, column=1, sticky="w", padx=5, pady=5); r += 1
        ttk.Label(register_frame, text="Empresa:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="e", padx=5, pady=5); 
        ttk.Entry(register_frame, textvariable=self.reg_empresa, width=30).grid(row=r, column=1, sticky="w", padx=5, pady=5); r += 1
        ttk.Label(register_frame, text="Rol Asignado:", background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="e", padx=5, pady=5); 
        ttk.Label(register_frame, text=self.reg_role.get(), background=self.COLOR_FONDO_PRINCIPAL, font=('Arial', 12, 'italic')).grid(row=r, column=1, sticky="w", padx=5, pady=5); r += 1
        
        ttk.Button(register_frame, text="Registrar y Acceder", command=self.attempt_register).grid(row=r, column=0, columnspan=2, pady=10)
        ttk.Button(register_frame, text="Volver a Login", command=self.show_login).grid(row=r + 1, column=0, columnspan=2, pady=5)


    def attempt_register(self):
        user = self.reg_username.get()
        pwd = self.reg_password.get()
        confirm_pwd = self.reg_confirm_password.get()
        nombre = self.reg_nombre_completo.get()
        empresa = self.reg_empresa.get()

        if not user or not pwd or not confirm_pwd:
            messagebox.showerror("Error de Registro", "Los campos de Usuario y Contraseña son obligatorios.")
            return
        if pwd != confirm_pwd:
            messagebox.showerror("Error de Registro", "Las contraseñas no coinciden.")
            return
        if user in self.users:
            messagebox.showerror("Error de Registro", f"El usuario '{user}' ya está registrado.")
            return

        self.users[user] = {"password": pwd, "role": self.reg_role.get()}
        self.profile_data[user] = {
            "Empresa": empresa if empresa else "No Especificada",
            "Contacto": nombre if nombre else user, "Email": "Pendiente",
            "Teléfono": "Pendiente", "Próxima Entrega": "N/A"
        }
        self.username.set(user); self.password.set(pwd)
        self.user_logged_in = True; self.user_role = self.users[user]["role"]
        self.reg_username.set(""); self.reg_password.set(""); self.reg_confirm_password.set("")
        self.reg_nombre_completo.set(""); self.reg_empresa.set("")
        self.update_nav_buttons(); self.show_perfil_rol()
        messagebox.showinfo("Registro Exitoso", f"¡Cuenta creada para {user}! Ahora ha iniciado sesión como {self.user_role}.")

    def logout(self):
        self.user_logged_in = False; self.user_role = ""
        self.username.set(""); self.password.set("")
        self.update_nav_buttons(); self.show_login()
        messagebox.showinfo("Cerrar Sesión", "Has cerrado la sesión correctamente.")

    def show_perfil_rol(self):
        if not self.user_logged_in:
            self.update_content_label("Acceso Denegado. Por favor, inicie sesión.", font=('Arial', 16, 'bold'))
            return
        self._show_proveedor_perfil() 

    def _show_proveedor_perfil(self):
        self.clear_content()
        
        current_user_key = self.username.get()
        if current_user_key == "proveedor": perfil_data_key = "Proveedor Principal"
        elif current_user_key in self.profile_data: perfil_data_key = current_user_key
        else: perfil_data_key = self.user_role
        perfil_data = self.profile_data.get(perfil_data_key, {
            "Empresa": "N/A", "Contacto": self.username.get(), "Email": "Actualice perfil", "Teléfono": "Actualice perfil", "Próxima Entrega": "N/A"
        })
        
        ttk.Label(self.content_frame, text=f"🚛 Panel de {self.user_role} (Gestión de Perfil)", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(20, 10))
        
        main_perfil_frame = ttk.Frame(self.content_frame, style="Content.TFrame")
        main_perfil_frame.pack(expand=True, fill="both", padx=20, pady=10)

        img_frame = ttk.Frame(main_perfil_frame, style="Content.TFrame")
        img_frame.pack(side="left", padx=20, pady=10, anchor="n")
        
        # [MODIFICADO] Añadir imagen de perfil (hola.png)
        img_label = self._create_image_label(img_frame, self.imgTk_perfil, "hola.png", (150, 150))
        img_label.pack()

        info_frame = ttk.Frame(main_perfil_frame, style="Content.TFrame")
        info_frame.pack(side="left", expand=True, fill="x", padx=10)
        
        perfil_frame = ttk.Frame(info_frame, style="Content.TFrame", padding=20); 
        perfil_frame.pack(pady=10)
        
        r = 0
        for key, value in perfil_data.items():
            ttk.Label(perfil_frame, text=f"{key}:", font=('Arial', 12, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="w", padx=10, pady=5)
            tk.Label(perfil_frame, text=value, background=self.COLOR_FONDO_PRINCIPAL, wraplength=400, justify="left", font=('Arial', 12)).grid(row=r, column=1, sticky="w", padx=10, pady=5)
            r += 1
        
        action_frame = ttk.Frame(info_frame, style="Content.TFrame"); 
        action_frame.pack(pady=20)
        
        edit_key = current_user_key if current_user_key in self.profile_data else "Proveedor Principal"
        ttk.Button(action_frame, text="✏️ Editar Perfil/Contacto", command=lambda: self._show_edit_form(edit_key)).pack(side="left", padx=10)
        ttk.Button(action_frame, text="📦 Ver Órdenes de Insumos", command=self.show_ordenes).pack(side="left", padx=10)
        ttk.Button(action_frame, text="💸 Facturación Pendiente", command=lambda: messagebox.showinfo("Facturación", "Proveedor: Funcionalidad de Facturación de Insumos entregados.")).pack(side="left", padx=10)

    def _show_edit_form(self, profile_key):
        # (Sin cambios, esta es una ventana emergente)
        current_data = self.profile_data[profile_key]
        edit_window = tk.Toplevel(self.root); edit_window.title(f"Editar Perfil de {profile_key}"); edit_window.geometry("500x400"); edit_window.configure(bg=self.COLOR_FONDO_PRINCIPAL)
        form_frame = ttk.Frame(edit_window, style="Content.TFrame", padding=20); form_frame.pack(pady=20, padx=20, expand=True)
        input_vars = {}
        r = 0
        for key, value in current_data.items():
            if key in ["Próxima Entrega"]: continue 
            ttk.Label(form_frame, text=f"{key}:", font=('Arial', 12, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="w", padx=10, pady=5)
            var = tk.StringVar(value=value); input_vars[key] = var
            ttk.Entry(form_frame, textvariable=var, width=35).grid(row=r, column=1, sticky="w", padx=10, pady=5)
            r += 1

        def save_changes():
            new_data = {}; changes_made = False
            for key in current_data:
                if key in input_vars:
                    new_value = input_vars[key].get()
                    if new_value != current_data[key]: changes_made = True
                    new_data[key] = new_value
                else: new_data[key] = current_data[key]
            
            if changes_made:
                self.profile_data[profile_key] = new_data 
                messagebox.showinfo("Éxito", f"Datos de Perfil de {profile_key} actualizados correctamente.")
                edit_window.destroy(); self.show_perfil_rol() 
            else:
                messagebox.showinfo("Sin cambios", "No se realizaron modificaciones en los datos del perfil."); edit_window.destroy()

        ttk.Button(form_frame, text="✅ Guardar Cambios", command=save_changes).grid(row=r, column=0, columnspan=2, pady=30)
        ttk.Button(form_frame, text="❌ Cancelar", command=edit_window.destroy).grid(row=r + 1, column=0, columnspan=2, pady=5)
        
    # --- [MODIFICADO] Funciones de Navegación (CON IMÁGENES) ---
        
    def show_inicio(self):
        texto_completo_inicio = ("Somos Lavandería Lavanderos \n\n" 
                                 "Hemos logrado el éxito porque nuestra prioridad es tu tiempo y la calidad "
                                 "en el cuidado de tu ropa. Nos especializamos en ofrecer un servicio integral a "
                                 "domicilio: tú agendas la recolección y la entrega a través de nuestra "
                                 "plataforma, y nosotros nos encargamos del resto.\n\n"
                                 "Nuestra Misión es ofrecer el mejor servicio de lavandería a domicilio, "
                                 "garantizando el cuidado de tu ropa con los más altos estándares de calidad.\n\n"
                                 "Nuestra Visión es ser la lavandería líder en el mercado, reconocida por "
                                 "la puntualidad en la recolección y entrega, y nuestro compromiso ecológico.")
        self.clear_content()
        center_frame = ttk.Frame(self.content_frame, style="Content.TFrame"); 
        center_frame.pack(expand=True, fill="both")
        
        ttk.Label(center_frame, text="🧼 ¡Somos expertos en el cuidado de tu ropa! 🧺", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(10, 10))
        
        # [MODIFICADO] Añadir imagen de inicio (proveedor.png)
        img_label = self._create_image_label(center_frame, self.imgTk_inicio, "proveedor.png", (250, 250))
        img_label.pack(pady=10)
        
        tk.Label(center_frame, text=texto_completo_inicio, font=('Arial', 14), foreground="black", background=self.COLOR_FONDO_PRINCIPAL, wraplength=800, justify="center").pack(pady=20, padx=50)
        
    def show_productos(self):
        productos_text = (
            "Como su proveedor oficial, le garantizamos la más alta calidad en:\n\n"
            "• **Detergentes Concentrados:** Para ropa blanca y de color.\n"
            "• **Cloro Industrial:** Blanqueador y desinfectante de alto rendimiento.\n"
            "• **Suavizantes y Aromatizantes:** Frescura y larga duración.\n"
            "• **Jabón Líquido Especializado:** Para telas delicadas.\n"
            "• **Desengrasantes y Pretratamientos:** Para manchas difíciles."
        )
        self.clear_content()
        ttk.Label(self.content_frame, text="🧴 Catálogo de Insumos de Limpieza", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(20, 10))

        main_prod_frame = ttk.Frame(self.content_frame, style="Content.TFrame")
        main_prod_frame.pack(expand=True, fill="both", padx=20, pady=10)

        img_frame = ttk.Frame(main_prod_frame, style="Content.TFrame")
        img_frame.pack(side="left", padx=30, pady=10, anchor="n")
        
        # [MODIFICADO] Añadir imagen de productos (productos.png)
        img_label = self._create_image_label(img_frame, self.imgTk_productos, "productos.png", (200, 200))
        img_label.pack()

        text_frame = ttk.Frame(main_prod_frame, style="Content.TFrame")
        text_frame.pack(side="left", expand=True, fill="x", padx=20)
        
        tk.Label(text_frame, text=productos_text, font=('Arial', 14), foreground="black", 
                 background=self.COLOR_FONDO_PRINCIPAL, wraplength=500, justify="left").pack(pady=10, anchor="w")

    def show_ordenes(self):
        self.clear_content()
        ttk.Label(self.content_frame, text="📦 Órdenes de Productos Pendientes (Proveedores)", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(20, 10))
        
        # [MODIFICADO] Añadir imagen de órdenes (producto.png)
        img_label = self._create_image_label(self.content_frame, self.imgTk_ordenes, "producto.png", (200, 200))
        img_label.pack(pady=10)
        
        ordenes_data = [
            ("ORD-001", "Detergente Concentrado (1000L)", "2025-11-30", "Pendiente de Envío"),
            ("ORD-002", "Cloro Industrial (300kg) + Suavizante (200L)", "2025-12-05", "En Proceso"),
            ("ORD-003", "Jabón Especializado (50L)", "2025-12-10", "Entregado (Pagar)")
        ]
        
        if self.user_logged_in and self.user_role == "Proveedor Principal":
            table_frame = ttk.Frame(self.content_frame, style="Content.TFrame")
            table_frame.pack(pady=10, padx=20, fill="x")
           
            headers = ["ID Orden", "Productos", "Fecha Requerida", "Estado"]
            for col, header in enumerate(headers):
                ttk.Label(table_frame, text=header, font=('Arial', 12, 'bold'), background=self.COLOR_FONDO_PRINCIPAL, borderwidth=1, relief="solid", padding=5).grid(row=0, column=col, sticky="nsew")
                table_frame.grid_columnconfigure(col, weight=1)

            for row, data in enumerate(ordenes_data, start=1):
                for col, item in enumerate(data):
                    color = "red" if "Pendiente" in item else ("orange" if "Proceso" in item else "green")
                    ttk.Label(table_frame, text=item, background=self.COLOR_FONDO_PRINCIPAL, foreground=color, borderwidth=1, relief="solid", padding=5).grid(row=row, column=col, sticky="nsew")
            
            ttk.Button(self.content_frame, text="➕ Crear Nueva Orden de Suministro", command=lambda: messagebox.showinfo("Nueva Orden", "Funcionalidad para iniciar una orden desde el proveedor.")).pack(pady=20)
        else:
            img_label.pack_forget() # Ocultamos la imagen de órdenes si no está logueado
            ttk.Label(self.content_frame, text="Debe iniciar sesión como Proveedor para ver las órdenes de productos.", 
                      font=('Arial', 14), background=self.COLOR_FONDO_PRINCIPAL, justify="center").pack(pady=50)

    def show_contacto(self):
        self.clear_content()
        ttk.Label(self.content_frame, text="📞 Contacto (Cliente: Lavandería Lavanderos)", font=('Arial', 18, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).pack(pady=(20, 10))
        
        main_contact_frame = ttk.Frame(self.content_frame, style="Content.TFrame")
        main_contact_frame.pack(expand=True, fill="both", padx=20, pady=10)

        img_frame = ttk.Frame(main_contact_frame, style="Content.TFrame")
        img_frame.pack(side="left", padx=30, pady=10, anchor="n")
        
        # [MODIFICADO] Añadir imagen de contacto (contacto.png)
        img_label = self._create_image_label(img_frame, self.imgTk_contacto, "contacto.png", (150, 150))
        img_label.pack()

        info_frame = ttk.Frame(main_contact_frame, style="Content.TFrame")
        info_frame.pack(side="left", expand=True, fill="x", padx=10)

        contact_frame = ttk.Frame(info_frame, style="Content.TFrame", padding=20)
        contact_frame.pack(pady=10)
        
        contact_info = {
            "Área": "Departamento de Compras y Suministros",
            "Gerente de Compras": "Sr. Juan Pérez",
            "Email (Para Órdenes)": "compras@lavanderialavanderos.com",
            "Email (Facturación)": "facturacion@lavanderialavanderos.com",
            "Teléfono Directo": "55 1234 5678",
            "Horario de Atención": "Lunes a Viernes, 9:00 AM - 5:00 PM"
        }
        
        r = 0
        for key, value in contact_info.items():
            ttk.Label(contact_frame, text=f"{key}:", font=('Arial', 12, 'bold'), background=self.COLOR_FONDO_PRINCIPAL).grid(row=r, column=0, sticky="w", padx=10, pady=8)
            tk.Label(contact_frame, text=value, background=self.COLOR_FONDO_PRINCIPAL, font=('Arial', 12), wraplength=400, justify="left").grid(row=r, column=1, sticky="w", padx=10, pady=8)
            r += 1
        
        ttk.Label(info_frame, text="Utilice esta información para consultas sobre órdenes de insumos,\nseguimiento de entregas o gestión de facturación.", 
                  font=('Arial', 12, 'italic'), background=self.COLOR_FONDO_PRINCIPAL, justify="center").pack(pady=20)


if __name__ == "__main__":
    root = tk.Tk()
    app = LavanderosWebApp(root)
    root.mainloop()