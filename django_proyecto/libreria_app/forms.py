from django import forms
from .models import Clientes, Direcciones, MetodosPago

# FORMULARIO PARA AGREGAR DIRECCIÓN
class DireccionForm(forms.ModelForm):
    class Meta:
        model = Direcciones
        fields = ['alias', 'calle', 'numero', 'interior', 'colonia', 
                 'ciudad', 'estado', 'cp', 'referencias', 'predeterminada']
        widgets = {
            'alias': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ej: Casa, Oficina, etc.'
            }),
            'calle': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Calle'
            }),
            'numero': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Número'
            }),
            'interior': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Interior (opcional)'
            }),
            'colonia': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Colonia'
            }),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ciudad'
            }),
            'estado': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Estado'
            }),
            'cp': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Código Postal'
            }),
            'referencias': forms.Textarea(attrs={
                'class': 'form-control', 
                'placeholder': 'Referencias adicionales',
                'rows': 3
            }),
            'predeterminada': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'alias': 'Alias (nombre para la dirección)',
            'predeterminada': 'Establecer como dirección predeterminada'
        }

# FORMULARIO PARA ACTUALIZAR CLIENTE
class ClienteForm(forms.ModelForm):
    class Meta:
        model = Clientes
        fields = ['nombre', 'apellido', 'correo', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Nombre'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Apellido'
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Correo electrónico'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Teléfono'
            }),
        }

# FORMULARIO PARA CHECKOUT 
class CheckoutForm(forms.Form):
    nombre = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre'
        }),
        label="Nombre"
    )
    
    apellido = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Apellido'
        }),
        label="Apellido"
    )
    
    correo = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        }),
        label="Correo electrónico"
    )
    
    direccion = forms.ModelChoiceField(
        queryset=Direcciones.objects.none(),
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        label="Dirección de envío",
        empty_label="Selecciona una dirección"
    )
    
    metodo_pago = forms.ModelChoiceField(
        queryset=MetodosPago.objects.filter(activo=True),
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        label="Método de pago",
        empty_label="Selecciona método de pago"
    )

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user and user.is_authenticated:
            try:
                cliente = Clientes.objects.get(user=user)
                
                # Poblar nombre, apellido y correo
                self.fields['nombre'].initial = cliente.nombre or user.first_name or ''
                self.fields['apellido'].initial = cliente.apellido or user.last_name or ''
                self.fields['correo'].initial = cliente.correo or user.email or ''
                
                # Obtener direcciones del cliente
                direcciones = Direcciones.objects.filter(clienteid=cliente)
                self.fields['direccion'].queryset = direcciones
                
                # Si no hay direcciones, mostrar mensaje
                if not direcciones.exists():
                    self.fields['direccion'].empty_label = "No tienes direcciones. Agrega una primero."
                    
            except Clientes.DoesNotExist:
                # Si no existe cliente, crear valores por defecto
                self.fields['nombre'].initial = user.first_name or ''
                self.fields['apellido'].initial = user.last_name or ''
                self.fields['correo'].initial = user.email or ''

    # Validaciones opcionales
    def clean_correo(self):
        correo = self.cleaned_data.get('correo')
        if correo and '@' not in correo:
            raise forms.ValidationError("Por favor ingresa un correo electrónico válido")
        return correo