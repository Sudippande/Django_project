from django.urls import path
from django.contrib.auth import views as auth_views
from core import views

urlpatterns = [
    # Public pages
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('plants/', views.plants, name='plants'),
    path('search/', views.plant_search, name='plant_search'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('sell/', views.sell, name='sell'),

    # Product pages
    path('product/<int:plant_id>/', views.product, name='product'),

    # Cart
    path('cart/', views.cart_view, name='cart'),
    # path('add-to-cart/<int:plant_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/add/<int:plant_id>/', views.add_to_cart, name='add_to_cart'),

    path('remove-from-cart/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),

    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:plant_id>/', views.toggle_wishlist, name='toggle_wishlist'),

    # Address
    path('address/add/', views.add_address, name='add_address'),
    path('address/delete/<int:address_id>/', views.delete_address, name='delete_address'),

    # Custom admin/dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Plants CRUD for admin-dashboard
    path('admin-dashboard/plants/', views.plant_list, name='plant_list'),
    path('admin-dashboard/plants/add/', views.plant_create, name='plant_create'),
    path('admin-dashboard/plants/<int:pk>/edit/', views.plant_update, name='plant_update'),
    path('admin-dashboard/plants/<int:pk>/delete/', views.plant_delete, name='plant_delete'),

    # Delete user from admin-dashboard
    path('admin-dashboard/delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('search-plants/', views.search_plants_ajax, name='search_plants_ajax'),

]
