from django.db import models
from django.contrib.auth.models import User

class Autores(models.Model):
    autorid = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'Autores'

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

class Editoriales(models.Model):
    editorialid = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    pais = models.CharField(max_length=100, null=True)

    class Meta:
        managed = False
        db_table = 'Editoriales'

    def __str__(self):
        return self.nombre

class Categorias(models.Model):
    categoriaid = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'Categorias'

    def __str__(self):
        return self.nombre

class Libros(models.Model):
    libroid = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True)
    editorialid = models.ForeignKey(Editoriales, on_delete=models.DO_NOTHING, db_column='EditorialID')
    categoriaid = models.ForeignKey(Categorias, on_delete=models.DO_NOTHING, db_column='CategoriaID')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    autores = models.ManyToManyField(Autores, through='LibrosAutores')
    imagenurl = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'Libros'

    def __str__(self):
        return self.titulo

class LibrosAutores(models.Model):
    libroid = models.ForeignKey(Libros, on_delete=models.DO_NOTHING, db_column='LibroID')
    autorid = models.ForeignKey(Autores, on_delete=models.DO_NOTHING, db_column='AutorID')

    class Meta:
        managed = False
        db_table = 'LibrosAutores'

class Clientes(models.Model):
    clienteid = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    correo = models.CharField(max_length=150, unique=True, null=True)
    telefono = models.CharField(max_length=20, null=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, db_column='user_id')  # Link a Django User

    class Meta:
        managed = False
        db_table = 'Clientes'

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

class MetodosPago(models.Model):
    metodopagoid = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255, null=True, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = 'MetodosPago'

    def __str__(self):
        return self.nombre

class Direcciones(models.Model):
    direccionid = models.AutoField(primary_key=True)
    clienteid = models.ForeignKey(Clientes, on_delete=models.DO_NOTHING, db_column='ClienteID')
    alias = models.CharField(max_length=100, null=True, blank=True)
    calle = models.CharField(max_length=200)
    numero = models.CharField(max_length=50, null=True, blank=True)
    interior = models.CharField(max_length=50, null=True, blank=True)
    colonia = models.CharField(max_length=150)
    ciudad = models.CharField(max_length=100)
    estado = models.CharField(max_length=100)
    cp = models.CharField(max_length=10)
    referencias = models.CharField(max_length=500, null=True, blank=True)
    predeterminada = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = 'Direcciones'

    def __str__(self):
        return f"{self.alias} - {self.calle} {self.numero}, {self.colonia}, {self.cp}"

class EstadosVenta(models.Model):
    estadoid = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'EstadosVenta'

    def __str__(self):
        return self.nombre

class Ventas(models.Model):
    ventaid = models.AutoField(primary_key=True)
    clienteid = models.ForeignKey(Clientes, on_delete=models.DO_NOTHING, db_column='ClienteID')
    fechaventa = models.DateTimeField(auto_now_add=False)  # Cambiado
    metodopagoid = models.ForeignKey(MetodosPago, on_delete=models.DO_NOTHING, db_column='MetodoPagoID', null=True, blank=True)
    direccionid = models.ForeignKey(Direcciones, on_delete=models.DO_NOTHING, db_column='DireccionID', null=True, blank=True)
    costoenvio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # ¡NUEVO CAMPO!
    estadoid = models.ForeignKey(EstadosVenta, on_delete=models.DO_NOTHING, db_column='EstadoID', default=1)

    class Meta:
        managed = False
        db_table = 'Ventas'
    
    def __str__(self):
        return f"Venta #{self.ventaid} - ${self.total}"

    def save(self, *args, **kwargs):
        # Si no tiene fecha, asignar fecha actual
        if not self.fechaventa:
            from django.utils import timezone
            self.fechaventa = timezone.now()
        super().save(*args, **kwargs)

class DetalleVentas(models.Model):
    detalleventaid = models.AutoField(primary_key=True)
    ventaid = models.ForeignKey(Ventas, on_delete=models.DO_NOTHING, db_column='VentaID')
    libroid = models.ForeignKey(Libros, on_delete=models.DO_NOTHING, db_column='LibroID')
    cantidad = models.IntegerField()
    preciounitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'DetalleVentas'