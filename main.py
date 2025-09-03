import json
import os
from datetime import datetime

class Producto:
    def __init__(self, id, nombre, precio, categoria, stock):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.categoria = categoria
        self.stock = stock
    
    def __str__(self):
        return f"{self.nombre} - ${self.precio} - Stock: {self.stock}"

class Usuario:
    def __init__(self, id, nombre, email, es_admin=False):
        self.id = id
        self.nombre = nombre
        self.email = email
        self.es_admin = es_admin
        self.carrito = []
        self.historial_compras = []

class Tienda:
    def __init__(self):
        self.productos = []
        self.usuarios = []
        self.usuario_actual = None
        self.cargar_datos()
    
    def cargar_datos(self):
        # Cargar productos
        try:
            with open('datos/productos.json', 'r') as f:
                datos = json.load(f)
                for p in datos:
                    self.productos.append(Producto(p['id'], p['nombre'], p['precio'], p['categoria'], p['stock']))
        except:
            # Datos de ejemplo si no existe el archivo
            productos_ejemplo = [
                {"id": 1, "nombre": "Laptop", "precio": 1200, "categoria": "Tecnología", "stock": 10},
                {"id": 2, "nombre": "Mouse", "precio": 25, "categoria": "Tecnología", "stock": 50},
                {"id": 3, "nombre": "Teclado", "precio": 45, "categoria": "Tecnología", "stock": 30},
                {"id": 4, "nombre": "Monitor", "precio": 300, "categoria": "Tecnología", "stock": 15},
                {"id": 5, "nombre": "Silla", "precio": 150, "categoria": "Muebles", "stock": 20}
            ]
            self.productos = [Producto(**p) for p in productos_ejemplo]
        
        # Cargar usuarios
        try:
            with open('datos/usuarios.json', 'r') as f:
                datos = json.load(f)
                for u in datos:
                    usuario = Usuario(u['id'], u['nombre'], u['email'], u.get('es_admin', False))
                    usuario.carrito = u.get('carrito', [])
                    usuario.historial_compras = u.get('historial_compras', [])
                    self.usuarios.append(usuario)
        except:
            # Usuario admin por defecto
            admin = Usuario(1, "Admin", "admin@tienda.com", True)
            self.usuarios.append(admin)
    
    def guardar_datos(self):
        # Crear directorio si no existe
        os.makedirs('datos', exist_ok=True)
        
        # Guardar productos
        productos_data = [{
            'id': p.id,
            'nombre': p.nombre,
            'precio': p.precio,
            'categoria': p.categoria,
            'stock': p.stock
        } for p in self.productos]
        
        with open('datos/productos.json', 'w') as f:
            json.dump(productos_data, f, indent=2)
        
        # Guardar usuarios
        usuarios_data = [{
            'id': u.id,
            'nombre': u.nombre,
            'email': u.email,
            'es_admin': u.es_admin,
            'carrito': u.carrito,
            'historial_compras': u.historial_compras
        } for u in self.usuarios]
        
        with open('datos/usuarios.json', 'w') as f:
            json.dump(usuarios_data, f, indent=2)
    
    def registrar_usuario(self):
        print("\n--- REGISTRO DE USUARIO ---")
        nombre = input("Nombre: ")
        email = input("Email: ")
        
        # Verificar si el email ya existe
        if any(u.email == email for u in self.usuarios):
            print("❌ Este email ya está registrado.")
            return
        
        nuevo_id = max([u.id for u in self.usuarios], default=0) + 1
        nuevo_usuario = Usuario(nuevo_id, nombre, email)
        self.usuarios.append(nuevo_usuario)
        self.guardar_datos()
        print("✅ Usuario registrado exitosamente!")
    
    def iniciar_sesion(self):
        print("\n--- INICIAR SESIÓN ---")
        email = input("Email: ")
        
        for usuario in self.usuarios:
            if usuario.email == email:
                self.usuario_actual = usuario
                print(f"✅ Bienvenido, {usuario.nombre}!")
                return
        
        print("❌ Usuario no encontrado.")
    
    def mostrar_productos(self):
        print("\n--- PRODUCTOS DISPONIBLES ---")
        for producto in self.productos:
            print(f"{producto.id}. {producto}")
    
    def agregar_al_carrito(self):
        self.mostrar_productos()
        try:
            id_producto = int(input("\nID del producto a agregar: "))
            cantidad = int(input("Cantidad: "))
            
            producto = next((p for p in self.productos if p.id == id_producto), None)
            
            if producto and producto.stock >= cantidad:
                # Buscar si el producto ya está en el carrito
                for item in self.usuario_actual.carrito:
                    if item['id'] == id_producto:
                        item['cantidad'] += cantidad
                        break
                else:
                    self.usuario_actual.carrito.append({
                        'id': id_producto,
                        'nombre': producto.nombre,
                        'precio': producto.precio,
                        'cantidad': cantidad
                    })
                
                producto.stock -= cantidad
                self.guardar_datos()
                print("✅ Producto agregado al carrito!")
            else:
                print("❌ Producto no disponible o stock insuficiente.")
        except ValueError:
            print("❌ Por favor, ingresa valores válidos.")
    
    def ver_carrito(self):
        if not self.usuario_actual.carrito:
            print("🛒 Tu carrito está vacío.")
            return
        
        print("\n--- TU CARRITO ---")
        total = 0
        for item in self.usuario_actual.carrito:
            subtotal = item['precio'] * item['cantidad']
            total += subtotal
            print(f"{item['nombre']} x{item['cantidad']} - ${subtotal}")
        
        print(f"\nTotal: ${total}")
    
    def realizar_compra(self):
        if not self.usuario_actual.carrito:
            print("❌ Tu carrito está vacío.")
            return
        
        self.ver_carrito()
        confirmar = input("\n¿Confirmar compra? (s/n): ").lower()
        
        if confirmar == 's':
            # Registrar compra en historial
            compra = {
                'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'items': self.usuario_actual.carrito.copy(),
                'total': sum(item['precio'] * item['cantidad'] for item in self.usuario_actual.carrito)
            }
            
            self.usuario_actual.historial_compras.append(compra)
            self.usuario_actual.carrito = []
            self.guardar_datos()
            print("✅ Compra realizada exitosamente!")
        else:
            print("❌ Compra cancelada.")
    
    def ver_historial(self):
        if not self.usuario_actual.historial_compras:
            print("📝 No tienes compras realizadas.")
            return
        
        print("\n--- HISTORIAL DE COMPRAS ---")
        for i, compra in enumerate(self.usuario_actual.historial_compras, 1):
            print(f"\nCompra #{i} - {compra['fecha']}")
            for item in compra['items']:
                print(f"  {item['nombre']} x{item['cantidad']} - ${item['precio'] * item['cantidad']}")
            print(f"  Total: ${compra['total']}")
    
    def menu_principal(self):
        while True:
            print("\n" + "="*40)
            print("          TIENDA PYTHON")
            print("="*40)
            
            if self.usuario_actual:
                print(f"👤 Usuario: {self.usuario_actual.nombre}")
                print("1. Ver productos")
                print("2. Agregar al carrito")
                print("3. Ver carrito")
                print("4. Realizar compra")
                print("5. Ver historial de compras")
                if self.usuario_actual.es_admin:
                    print("6. Panel de administración")
                print("7. Cerrar sesión")
                print("8. Salir")
            else:
                print("1. Iniciar sesión")
                print("2. Registrarse")
                print("3. Ver productos")
                print("4. Salir")
            
            opcion = input("\nSelecciona una opción: ")
            
            if self.usuario_actual:
                if opcion == "1":
                    self.mostrar_productos()
                elif opcion == "2":
                    self.agregar_al_carrito()
                elif opcion == "3":
                    self.ver_carrito()
                elif opcion == "4":
                    self.realizar_compra()
                elif opcion == "5":
                    self.ver_historial()
                elif opcion == "6" and self.usuario_actual.es_admin:
                    self.panel_administracion()
                elif opcion == "7":
                    self.usuario_actual = None
                    print("👋 Sesión cerrada.")
                elif opcion == "8":
                    print("¡Gracias por visitar nuestra tienda!")
                    break
                else:
                    print("❌ Opción no válida.")
            else:
                if opcion == "1":
                    self.iniciar_sesion()
                elif opcion == "2":
                    self.registrar_usuario()
                elif opcion == "3":
                    self.mostrar_productos()
                elif opcion == "4":
                    print("¡Gracias por visitar nuestra tienda!")
                    break
                else:
                    print("❌ Opción no válida.")
    
    def panel_administracion(self):
        if not self.usuario_actual or not self.usuario_actual.es_admin:
            print("❌ Acceso denegado.")
            return
        
        while True:
            print("\n--- PANEL DE ADMINISTRACIÓN ---")
            print("1. Agregar producto")
            print("2. Editar producto")
            print("3. Ver todos los usuarios")
            print("4. Volver al menú principal")
            
            opcion = input("\nSelecciona una opción: ")
            
            if opcion == "1":
                self.agregar_producto()
            elif opcion == "2":
                self.editar_producto()
            elif opcion == "3":
                self.ver_usuarios()
            elif opcion == "4":
                break
            else:
                print("❌ Opción no válida.")
    
    def agregar_producto(self):
        print("\n--- AGREGAR PRODUCTO ---")
        try:
            nombre = input("Nombre: ")
            precio = float(input("Precio: "))
            categoria = input("Categoría: ")
            stock = int(input("Stock: "))
            
            nuevo_id = max([p.id for p in self.productos], default=0) + 1
            nuevo_producto = Producto(nuevo_id, nombre, precio, categoria, stock)
            self.productos.append(nuevo_producto)
            self.guardar_datos()
            print("✅ Producto agregado exitosamente!")
        except ValueError:
            print("❌ Por favor, ingresa valores válidos.")
    
    def editar_producto(self):
        self.mostrar_productos()
        try:
            id_producto = int(input("\nID del producto a editar: "))
            producto = next((p for p in self.productos if p.id == id_producto), None)
            
            if producto:
                print(f"\nEditando: {producto}")
                producto.nombre = input(f"Nuevo nombre ({producto.nombre}): ") or producto.nombre
                nuevo_precio = input(f"Nuevo precio ({producto.precio}): ")
                if nuevo_precio:
                    producto.precio = float(nuevo_precio)
                producto.categoria = input(f"Nueva categoría ({producto.categoria}): ") or producto.categoria
                nuevo_stock = input(f"Nuevo stock ({producto.stock}): ")
                if nuevo_stock:
                    producto.stock = int(nuevo_stock)
                
                self.guardar_datos()
                print("✅ Producto actualizado!")
            else:
                print("❌ Producto no encontrado.")
        except ValueError:
            print("❌ Por favor, ingresa valores válidos.")
    
    def ver_usuarios(self):
        print("\n--- USUARIOS REGISTRADOS ---")
        for usuario in self.usuarios:
            tipo = "Admin" if usuario.es_admin else "Cliente"
            print(f"{usuario.id}. {usuario.nombre} ({usuario.email}) - {tipo}")

def main():
    tienda = Tienda()
    tienda.menu_principal()

if __name__ == "__main__":
    main()