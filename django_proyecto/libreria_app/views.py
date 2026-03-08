from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView   
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.contrib import messages   

# Modelos
from .models import Libros, Clientes, Ventas, DetalleVentas, Direcciones, MetodosPago

# Forms
from .forms import CheckoutForm, DireccionForm

# ======= VISTAS PRINCIPALES ===========

class IndexView(ListView):
    model = Libros
    template_name = 'libreria_app/index.html'
    context_object_name = 'libros'
    paginate_by = 6
    queryset = Libros.objects.order_by('titulo')


class LibroDetailView(DetailView):
    model = Libros
    template_name = 'libreria_app/libro_detail.html'
    context_object_name = 'libro'


def agregar_al_carrito(request, libroid):
    libro = get_object_or_404(Libros, pk=libroid)
    if libro.stock <= 0:
        return redirect('index')

    carrito = request.session.get('carrito', [])
    encontrado = False
    for item in carrito:
        if item['id'] == libro.libroid:
            if libro.stock > item['cantidad']:
                item['cantidad'] += 1
            encontrado = True
            break

    if not encontrado:
        carrito.append({'id': libro.libroid, 'titulo': libro.titulo,
                        'precio': float(libro.precio), 'cantidad': 1})

    request.session['carrito'] = carrito
    return redirect('index')


def remover_del_carrito(request, index):
    carrito = request.session.get('carrito', [])
    if 0 <= index < len(carrito):
        del carrito[index]
        request.session['carrito'] = carrito
    return redirect('carrito')


def carrito(request):
    carrito = request.session.get('carrito', [])
    total = sum(item['precio'] * item['cantidad'] for item in carrito)
    return render(request, 'libreria_app/carrito.html', {'carrito': carrito, 'total': total})


# ==================== CHECKOUT ====================

@login_required
@transaction.atomic
def checkout(request):
    carrito = request.session.get('carrito', [])
    
    if not carrito:
        messages.warning(request, "Tu carrito está vacío")
        return redirect('carrito')
    
    # Calcular totales
    for item in carrito:
        item['subtotal'] = item['precio'] * item['cantidad']
    
    total_carrito = sum(item['subtotal'] for item in carrito)
    costo_envio = 0.00
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST, user=request.user)
        
        if form.is_valid():
            try:
                # 1. Crear nuevo cliente
                cliente = Clientes.objects.create(
                    user=None,
                    nombre=form.cleaned_data['nombre'],
                    apellido=form.cleaned_data['apellido'],
                    correo=form.cleaned_data['correo']
                )
                
                print(f"✅ CLIENTE: {cliente.nombre} {cliente.apellido}, Correo: {cliente.correo}")
                
                # 2. Crear venta
                from django.utils import timezone
                
                venta = Ventas.objects.create(
                    clienteid=cliente,
                    metodopagoid=form.cleaned_data['metodo_pago'],
                    direccionid=form.cleaned_data['direccion'],
                    costoenvio=costo_envio,
                    total=total_carrito + costo_envio,
                    estadoid_id=7,
                    fechaventa=timezone.now()
                )
                
                print(f"✅ VENTA CREADA - ID: {venta.ventaid}")
                
                # 3. Crear detalles de venta
                for item in carrito:
                    libro = Libros.objects.get(libroid=item['id'])
                    
                    DetalleVentas.objects.create(
                        ventaid=venta,
                        libroid=libro,
                        cantidad=item['cantidad'],
                        preciounitario=item['precio']
                    )
                    
                    libro.stock -= item['cantidad']
                    if libro.stock < 0:
                        libro.stock = 0
                    libro.save()
                
                # 4. Vaciar carrito
                if 'carrito' in request.session:
                    del request.session['carrito']
                    request.session.modified = True
                
                # 5. Mensaje de éxito
                messages.success(
                    request,
                    f"¡Compra exitosa {cliente.nombre}!<br>"
                    f"Orden: #{venta.ventaid}<br>"
                    f"Total: ${venta.total:.2f}<br>"
                    f"Correo: {cliente.correo}"
                )
                
                return redirect('index')
                
            except Exception as e:
                print(f"❌ ERROR: {str(e)}")
                messages.error(request, f"❌ Error: {str(e)}")
        else:
            messages.error(request, "❌ Por favor corrige los errores en el formulario.")
    else:
        form = CheckoutForm(user=request.user)
    
    context = {
        'form': form,
        'carrito': carrito,
        'total': total_carrito,
        'costo_envio': costo_envio,
    }
    
    return render(request, 'libreria_app/checkout.html', context)


# ==================== AGREGAR DIRECCIÓN ====================

class AgregarDireccionView(CreateView):
    model = Direcciones
    form_class = DireccionForm
    template_name = 'libreria_app/agregar_direccion.html'
    success_url = reverse_lazy('checkout')

    def form_valid(self, form):
        cliente = Clientes.objects.get(user=self.request.user)
        form.instance.clienteid = cliente
        return super().form_valid(form)


# ==================== TEST IMÁGENES ====================
def test_imagenes(request):
    libros = Libros.objects.filter(imagenurl__isnull=False).order_by('libroid')[:10]
    return render(request, 'libreria_app/test.html', {'libros': libros})


from django.core.paginator import Paginator
from django.shortcuts import render
from django.db.models import Q

def catalogo_completo(request):
    # Obtener todos los libros
    libros_list = Libros.objects.all()
    
    # Búsqueda
    query = request.GET.get('q')
    if query:
        libros_list = libros_list.filter(
            Q(titulo__icontains=query) |
            Q(isbn__icontains=query) |
            Q(autores__nombre__icontains=query) |
            Q(autores__apellido__icontains=query)
        ).distinct()
    
    # Ordenar por título por defecto
    libros_list = libros_list.order_by('titulo')
    
    # Paginación (12 libros por página)
    paginator = Paginator(libros_list, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'libreria_app/catalogo.html', {
        'libros': page_obj,
        'page_obj': page_obj
    })