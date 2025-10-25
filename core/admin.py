from django.contrib import admin
from .models import UserProfile, Plant, Wishlist, Address, CartItem, Order, OrderItem
from .models import PlantImage
from django.utils.html import format_html

class PlantImageInline(admin.TabularInline):
    model = PlantImage
    extra = 1  # number of extra empty fields to add
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:50px;" />', obj.image.url)
        return "-"
    image_preview.short_description = 'Preview'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'profile_picture', 'bio')
    search_fields = ('user__username', 'user__email')

@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'discount_price', 'is_most_bought', 'is_featured', 'image_preview')
    list_filter = ('category', 'is_most_bought', 'is_featured')
    search_fields = ('name', 'description')
    inlines = [PlantImageInline]

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:50px;" />', obj.image.url)
        return "-"
    image_preview.short_description = 'Main Image'
    
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'plant', 'added_at')
    search_fields = ('user__username', 'plant__name')

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'address_line', 'city', 'zipcode', 'default')
    search_fields = ('user__username', 'full_name', 'address_line')
