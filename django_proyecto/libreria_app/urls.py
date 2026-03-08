# libreria_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Páginas principales
    path('', views.IndexView.as_view(), name='index'),
    path('catalogo/', views.catalogo_completo, name='catalogo'),
    
    # Libros
    path('libro/<int:pk>/', views.LibroDetailView.as_view(), name='libro_detail'),
    
    # Carrito
    path('agregar/<int:libroid>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('remover/<int:index>/', views.remover_del_carrito, name='remover_del_carrito'),
    path('carrito/', views.carrito, name='carrito'),
    
    # Checkout
    path('checkout/', views.checkout, name='checkout'),
    path('agregar-direccion/', views.AgregarDireccionView.as_view(), name='agregar_direccion'),
    
    # Test
    path('test/', views.test_imagenes, name='test'),
]