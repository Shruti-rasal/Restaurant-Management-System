from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
# Create your models here.

class ItemList(models.Model):
    Category_name = models.CharField(max_length=50)

    def __str__(self):
        return self.Category_name

class Items(models.Model):
    item_name = models.CharField(max_length=50)
    description = models.TextField(blank=False)
    price = models.IntegerField()
    category = models.ForeignKey(ItemList,related_name="name",on_delete=models.CASCADE)
    image = models.ImageField(upload_to='Items/',blank=True)
    
    def __str__(self):
        return self.item_name


class AboutUs(models.Model):
    description = models.TextField(blank=False)
    
    def __str__(self):
        return self.description


class MenuItem(models.Model):
    item_name = models.CharField(max_length=100)
    price = models.FloatField()
    description = models.TextField()
    image = models.ImageField(upload_to='menu_images/')


class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField(default='good')
    rating = models.IntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.rating}⭐"
    


class BookTable(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    user_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    total_person = models.IntegerField()
    booking_date = models.DateField()

    def __str__(self):
        return f"{self.user.username} - {self.booking_date}"

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(Items, on_delete=models.CASCADE)  # Or MenuItem
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.total_price = self.item.price * self.quantity
        super().save(*args, **kwargs)


    def __str__(self):
        return f"{self.item.item_name} ({self.user.username})"


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=100)
    quantity = models.IntegerField(default=1)
    price = models.FloatField()
    payment_mode = models.CharField(max_length=50, null=True, blank=True, default="COD")  # 🆕 Added
    status = models.CharField(max_length=50, default="Pending")     # 🆕 Added
    order_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.item_name} ({self.status})"


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.user.username