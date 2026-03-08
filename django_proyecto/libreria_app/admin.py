from django.contrib import admin
from .models import Autores, Editoriales, Categorias, Libros, LibrosAutores, Clientes, Ventas, DetalleVentas, MetodosPago, Direcciones, EstadosVenta

@admin.register(Autores)
class AutoresAdmin(admin.ModelAdmin):
    list_display = ('autorid', 'nombre', 'apellido')
    search_fields = ('nombre', 'apellido')

@admin.register(Editoriales)
class EditorialesAdmin(admin.ModelAdmin):
    list_display = ('editorialid', 'nombre', 'pais')
    search_fields = ('nombre',)

@admin.register(Categorias)
class CategoriasAdmin(admin.ModelAdmin):
    list_display = ('categoriaid', 'nombre')
    search_fields = ('nombre',)

@admin.register(Libros)
class LibrosAdmin(admin.ModelAdmin):
    list_display = ('libroid', 'titulo', 'isbn', 'precio', 'stock')
    search_fields = ('titulo', 'isbn')
    list_filter = ('editorialid', 'categoriaid')

@admin.register(LibrosAutores)
class LibrosAutoresAdmin(admin.ModelAdmin):
    list_display = ('libroid', 'autorid')

@admin.register(Clientes)
class ClientesAdmin(admin.ModelAdmin):
    list_display = ('clienteid', 'nombre', 'apellido', 'correo')
    search_fields = ('nombre', 'apellido', 'correo')

@admin.register(DetalleVentas)
class DetalleVentasAdmin(admin.ModelAdmin):
    list_display = ('detalleventaid', 'ventaid', 'libroid', 'cantidad', 'preciounitario')
    
@admin.register(MetodosPago)
class MetodosPagoAdmin(admin.ModelAdmin):
    list_display = ('metodopagoid', 'nombre', 'activo')
    search_fields = ('nombre',)

@admin.register(Direcciones)
class DireccionesAdmin(admin.ModelAdmin):
    list_display = ('direccionid', 'clienteid', 'alias', 'calle', 'predeterminada')
    list_filter = ('predeterminada',)
    search_fields = ('alias', 'calle', 'colonia')

@admin.register(EstadosVenta)
class EstadosVentaAdmin(admin.ModelAdmin):
    list_display = ('estadoid', 'nombre')


# Actualiza VentasAdmin 
class DetalleVentasInline(admin.TabularInline):
    model = DetalleVentas
    extra = 0
    fields = ('libroid', 'cantidad', 'preciounitario')
    readonly_fields = ('libroid', 'cantidad', 'preciounitario')
@admin.register(Ventas)
class VentasAdmin(admin.ModelAdmin):
    list_display = ('ventaid', 'cliente_nombre', 'fechaventa', 'total_venta', 'metodopagoid', 'direccion_alias', 'costoenvio', 'estadoid')
    list_filter = ('estadoid', 'metodopagoid', 'fechaventa')
    search_fields = ('ventaid', 'clienteid__nombre', 'clienteid__apellido')
    date_hierarchy = 'fechaventa'
    inlines = [DetalleVentasInline]

    def cliente_nombre(self, obj):
        return f"{obj.clienteid.nombre} {obj.clienteid.apellido}"
    cliente_nombre.short_description = 'Cliente'
    cliente_nombre.admin_order_field = 'clienteid__nombre'

    def total_venta(self, obj):
        total = sum(d.preciounitario * d.cantidad for d in obj.detalleventas_set.all())
        return f"${total:,.2f}"
    total_venta.short_description = 'Total'

    def direccion_alias(self, obj):
        if obj.direccionid:
            return obj.direccionid.alias or f"{obj.direccionid.calle} {obj.direccionid.numero}"
        return "Sin dirección"
    direccion_alias.short_description = 'Dirección'




