from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

# -------------------------------
# User Profile
# -------------------------------
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(
        upload_to='profile_pics/', default='profile_pics/default.png'
    )
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


# Automatically create and save UserProfile
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()


# -------------------------------
# Plant Model
# -------------------------------
class Plant(models.Model):
    CATEGORY_CHOICES = [
        ('Indoor', 'Indoor'),
        ('Outdoor', 'Outdoor'),
        ('Succulents', 'Succulents'),
        ('Flowering', 'Flowering'),
    ]

    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True
    )
    sold = models.PositiveIntegerField(default=0)
    reviews = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Indoor')
    image = models.ImageField(upload_to='plants/')
    created_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    height = models.CharField(max_length=50, blank=True, null=True)
    light = models.CharField(max_length=50, blank=True, null=True)
    water = models.CharField(max_length=50, blank=True, null=True)
    origin = models.CharField(max_length=50, blank=True, null=True)
    is_most_bought = models.BooleanField(default=False, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)

    def __str__(self):
        return self.name

    def get_discount_percentage(self):
        if self.discount_price and self.price:
            return int((self.price - self.discount_price) / self.price * 100)
        return 0

# multiple image
class PlantImage(models.Model):
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='plants/gallery/')

    def __str__(self):
        return f"{self.plant.name} Image"




# -------------------------------
# Cart Item
# -------------------------------
class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return (self.plant.discount_price or self.plant.price) * self.quantity

    def __str__(self):
        return f"{self.user.username} - {self.plant.name}"


# -------------------------------
# Orders
# -------------------------------
PAYMENT_CHOICES = [
    ('card', 'Credit Card'),
    ('paypal', 'PayPal'),
    ('cod', 'Cash on Delivery'),
]

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=50)
    zipcode = models.CharField(max_length=20)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    total_amount = models.FloatField()
    date_ordered = models.DateTimeField(default=timezone.now)

   
    def __str__(self):
        return f"Order {self.id} - {self.user.username}"

    @property
    def total_price(self):
        """Calculate total from related OrderItems"""
        return sum(item.subtotal() for item in self.items.all())

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.FloatField()

    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.plant.name} x {self.quantity}"


# -------------------------------
# Wishlist
# -------------------------------
class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'plant')

    def __str__(self):
        return f"{self.user.username} - {self.plant.name}"


# -------------------------------
# Address
# -------------------------------
class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    address_line = models.CharField(max_length=200)
    city = models.CharField(max_length=50)
    zipcode = models.CharField(max_length=20)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    default = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.default:
            Address.objects.filter(user=self.user, default=True).update(default=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name} - {self.address_line}"
