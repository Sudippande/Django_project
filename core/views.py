from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm
from .models import UserProfile,Plant,Wishlist, Address, Plant,CartItem, Order, OrderItem
from .forms import UserProfileForm,PlantForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q

# Home page

def index(request):
    all_plants = Plant.objects.all()
    most_bought = Plant.objects.filter(is_most_bought=True)
    featured = Plant.objects.filter(is_featured=True)
    
    context = {
        'plants': all_plants,
        'most_bought': most_bought,
        'featured': featured,
    }
    return render(request, 'index.html', context)

def plant_search(request):
    query = request.GET.get('q', '')
    results = Plant.objects.filter(name__icontains=query) if query else []
    return render(request, 'plant_search.html', {'query': query, 'results': results})


def about(request):
    return render(request, 'about.html')

def plants(request):
    plants = Plant.objects.all()

    # Optional: filter by category if needed
    category = request.GET.get('category')
    if category and category != 'All Plants':
        plants = plants.filter(category=category)

    context = {
        'plants': plants
    }
    return render(request, 'plants.html', context)

def contact(request):
    return render(request, 'contact.html')



def product(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)
    return render(request, 'product.html', {'plant': plant})



@login_required
def profile(request):
    # Get or create profile for logged in user
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'profile.html', {'profile': profile, 'form': form})


def sell(request):
    return render(request, 'sell.html')

# Registration
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})
    

# Login
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                auth_login(request, user)
                messages.success(request, f'Welcome {user.username}!')
                return redirect('index')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

# Logout
def logout_view(request):
    auth_logout(request)
    messages.success(request, "You have successfully logged out.")
    return redirect('index')  # Redirect to home page

def order(request):
    return render(request,'order.html')


@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    subtotal = sum(item.subtotal() for item in cart_items)
    shipping = 5  # Flat shipping fee
    total = subtotal + shipping
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'cart.html', context)

@login_required
def add_to_cart(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, plant=plant)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f"{plant.name} added to your cart.")
    return redirect('cart')

@login_required
def remove_from_cart(request, cart_item_id):
    item = get_object_or_404(CartItem, id=cart_item_id, user=request.user)
    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('cart')


@login_required
def checkout_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items:
        messages.warning(request, "Your cart is empty. Add items before checkout.")
        return redirect('plants')

    subtotal = sum(item.subtotal() for item in cart_items)
    shipping = 5
    total = subtotal + shipping

    if request.method == 'POST':
        full_name = request.POST['fullname']
        email = request.POST['email']
        address = request.POST['address']
        city = request.POST['city']
        zipcode = request.POST['zipcode']
        payment_method = request.POST['payment']

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            address=address,
            city=city,
            zipcode=zipcode,
            payment_method=payment_method,
            total_amount=total
        )

        # Create order items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                plant=item.plant,
                quantity=item.quantity,
                price=item.plant.discount_price or item.plant.price
            )
        # Clear cart
        cart_items.delete()

        messages.success(request, "Your order has been placed successfully!")
        return redirect('index')

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'checkout.html', context)

# Add/Remove Wishlist
@login_required
def toggle_wishlist(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)
    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, plant=plant)
    if not created:
        wishlist_item.delete()
        messages.info(request, f"{plant.name} removed from your wishlist.")
    else:
        messages.success(request, f"{plant.name} added to your wishlist.")
    return redirect('plants')

# Display Wishlist
@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, 'wishlist.html', {'wishlist_items': wishlist_items})

# Add Address
@login_required
def add_address(request):
    if request.method == 'POST':
        full_name = request.POST['full_name']
        email = request.POST['email']
        address_line = request.POST['address_line']
        city = request.POST['city']
        zipcode = request.POST['zipcode']
        phone = request.POST.get('phone_number', '')
        default = request.POST.get('default', False)

        if default:
            # Remove default from previous addresses
            Address.objects.filter(user=request.user, default=True).update(default=False)

        Address.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            address_line=address_line,
            city=city,
            zipcode=zipcode,
            phone_number=phone,
            default=default
        )
        messages.success(request, "Address added successfully!")
        return redirect('profile')
    return render(request, 'add_address.html')

# Delete Address
@login_required
def delete_address(request, address_id):
    address = get_object_or_404(Address, id=address_id, user=request.user)
    address.delete()
    messages.success(request, "Address removed successfully!")
    return redirect('profile')

def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect("index")

    total_plants_sold = sum(plant.sold for plant in Plant.objects.all())
    total_users = User.objects.count()
    total_orders = Order.objects.count()
    total_revenue = sum(order.total_amount for order in Order.objects.all())

    context = {
        "total_plants_sold": total_plants_sold,
        "total_users": total_users,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "users": User.objects.all(),
        "plants": Plant.objects.all(),
        "orders": Order.objects.all().order_by("-date_ordered")[:10],
    }
    return render(request, "admin_dashboard.html", context)

# List all plants
def plant_list(request):
    plants = Plant.objects.all()
    return render(request, 'plants/plants_list.html', {'plants': plants})

# Add new plant
def plant_create(request):
    if request.method == 'POST':
        form = PlantForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('plant_list')
    else:
        form = PlantForm()
    return render(request, 'plants/plant_form.html', {'form': form})

# Update plant
def plant_update(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    if request.method == 'POST':
        form = PlantForm(request.POST, request.FILES, instance=plant)
        if form.is_valid():
            form.save()
            return redirect('plant_list')
    else:
        form = PlantForm(instance=plant)
    return render(request, 'plants/plant_form.html', {'form': form})

# Delete plant
def plant_delete(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    if request.method == "POST":
        plant.delete()
        messages.success(request, "Plant deleted successfully.")
        return redirect('admin_dashboard')
    return render(request, 'plants/plant_confirm_delete.html', {'plant': plant})

def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect('admin_dashboard')



from django.http import JsonResponse

def search_plants_ajax(request):
    query = request.GET.get('q', '')
    data = []
    if query:
        plants = Plant.objects.filter(name__icontains=query)[:10]
        data = [{"id": p.id, "name": p.name} for p in plants]
    return JsonResponse(data, safe=False)