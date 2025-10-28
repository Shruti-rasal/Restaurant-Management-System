from django.shortcuts import render,HttpResponse,render, redirect, get_object_or_404
from Base_App.models import ItemList,Items,AboutUs,Feedback,BookTable
from django.contrib.auth import authenticate, login, logout ,update_session_auth_hash
from django.contrib import messages
from django.db.models import Sum
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import *
from django.utils import timezone

# Create your views here.
def Home_view(request):
    categories = ItemList.objects.all()
    items = Items.objects.all()

    items_by_category = {}
    for cat in categories:
        items_by_category[cat] = items.filter(category=cat)[:3]  # only first 3 of each

    review = Feedback.objects.all()
    return render(request, "home.html", {
        "categories": categories,
        "items_by_category": items_by_category,
        "review": review
    })


@login_required(login_url='/login/')
def addtocart(request, item_id):
    user = request.user
    try:
        item = Items.objects.get(id=item_id)  # Or MenuItem
    except Items.DoesNotExist:
        messages.error(request, "Item not found.")
        return redirect('Home_view')

    cart_item, created = Cart.objects.get_or_create(user=user, item=item)
    if not created:
        cart_item.quantity += 1
    cart_item.save()  # total_price auto-calculated in save()

    messages.success(request, f"{item.item_name} added to cart!")
    return redirect('Menu_view')

@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum([item.total_price() for item in cart_items])
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

@login_required
def place_order(request):
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    total_amount = sum([item.total_price() for item in cart_items])
    order = Order.objects.create(user=request.user, total_amount=total_amount)
    order.cart_items.set(cart_items)
    cart_items.delete()  # Clear cart after order

    messages.success(request, "Order placed successfully! Payment: Cash on Delivery.")
    return redirect('customer_dashboard')

@login_required
def remove_cart_item(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id, user=request.user)
    cart_item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('customer_dashboard')

def About_view(request):
    data = AboutUs.objects.all()
    return render(request, "about.html",{'data':data})


def Menu_view(request):
    items = Items.objects.all()
    categories = ItemList.objects.all()  # Renamed variable
    return render(request, "menu.html", {'items': items, 'categories': categories})


@login_required(login_url='customer_login')
def Book_table_view(request):
    if request.method == "POST":
        user = request.user
        total_person = request.POST.get("total_person")
        booking_date = request.POST.get("booking_date")
        phone_number = request.POST.get("phone_number")
        BookTable.objects.create(
            user=user,
            user_name=user.username,
            phone_number=phone_number,  # if you store this in profile
            email=user.email,
            total_person=total_person,
            booking_date=booking_date
        )

        messages.success(request, "Your table has been booked successfully!")
        return redirect("customer_dashboard")

    return render(request, "book_table.html")

def feedback(request):
    if request.method == "POST":
        user_name = request.POST.get("user_name", "").strip()
        description = request.POST.get("description", "").strip()
        rating = request.POST.get("rating", "").strip()
        image = request.FILES.get("image")  # ✅ Capture image from request.FILES

        if user_name and description and rating:
            feedback_entry = Feedback(user_name=user_name, description=description, rating=rating, image=image)
            feedback_entry.save()
            return redirect("feedback")  # ✅ Redirect after saving

    return render(request, "feedback.html")

@login_required(login_url='/login/')
def payment_page(request):
    user = request.user
    cart_items = Cart.objects.filter(user=user)

    # Calculate final total
    total = sum(cart.total_price for cart in cart_items)

    context = {
        'cart_items': cart_items,
        'total': total
    }
    return render(request, 'payment.html', context)

def customer_register(request):
    if request.method == "POST":
        fullname = request.POST['fullname']
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        mobile = request.POST['mobile']
        address = request.POST['address']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('customer_register')

        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=fullname,
            email=email
        )
        CustomerProfile.objects.create(user=user, mobile=mobile, address=address)
        messages.success(request, "Registration successful! Please login.")
        return redirect('customer_login')

    return render(request, 'customer_register.html')

def customer_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            # Add a success message for the dashboard page
            messages.success(request, "Login Successful! Welcome back.")
            return redirect('customer_dashboard')
        else:
            # Show error message on login page
            messages.error(request, "Invalid credentials. Please try again.")
            return redirect('customer_login')  # Optional: reload login page

    return render(request, 'customer_login.html')

@login_required(login_url='customer_login')
def customer_dashboard(request):
    user = request.user
    bookings = BookTable.objects.filter(user=user)
    orders = Order.objects.filter(user=user)
    feedbacks = Feedback.objects.filter(user=user)
    cart_items = Cart.objects.filter(user=user, status="Pending") 
    total = cart_items.aggregate(total_price=Sum('total_price'))['total_price'] or 0
    return render(request, 'customer_dashboard.html', {
        'bookings': bookings,
        'orders': orders,
        'feedbacks': feedbacks,
        'cart_items': cart_items,
        'total': total,
    })



@login_required
def edit_profile(request):
    user = request.user
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        email = request.POST.get('email')

        if User.objects.exclude(pk=user.pk).filter(username=email).exists():
            messages.error(request, "Email already taken.")
            return redirect('customer_dashboard')

        user.first_name = fullname
        user.username = email
        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('customer_dashboard')
    return redirect('customer_dashboard')

@login_required(login_url='/login/')
def increase_cart_item(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id, user=request.user)
    cart_item.quantity += 1
    cart_item.total_price = cart_item.quantity * cart_item.item.price
    cart_item.save()
    return redirect('customer_dashboard')

@login_required
def confirm_payment(request):
    user = request.user
    cart_items = Cart.objects.filter(user=user)
    total = cart_items.aggregate(total=Sum('total_price'))['total'] or 0

    if request.method == 'POST':
        pay_mode = request.POST.get('payment_mode')

        # Create orders for each item in cart
        for cart_item in cart_items:
            Order.objects.create(
                user=user,
                item_name=cart_item.item.item_name,  # ✅ correct relation
                quantity=cart_item.quantity,
                price=cart_item.total_price,
                payment_mode=pay_mode,
                status="Order Placed",
                order_date=timezone.now()
            )

        # Clear cart after order is placed
        cart_items.delete()

        # Pass context to success page
        context = {
            'payment_mode': pay_mode,
            'total_amount': total,
            'status': "Order Placed Successfully ✅",
        }
        return render(request, 'order_success.html', context)

    # If accessed without POST
    return redirect('customer_dashboard')

@login_required(login_url='/login/')
def decrease_cart_item(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id, user=request.user)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.total_price = cart_item.quantity * cart_item.item.price
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('customer_dashboard')

@login_required
def change_password(request):
    user = request.user
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not user.check_password(old_password):
            messages.error(request, "Old password is incorrect.")
            return redirect('customer_dashboard')

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('customer_dashboard')

        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Password changed successfully!")
        return redirect('customer_dashboard')
    return redirect('customer_dashboard')

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(BookTable, id=booking_id)
    booking.delete()
    messages.success(request, "Your booking has been cancelled successfully.")
    return redirect('customer_dashboard')

def customer_logout(request):
    logout(request)
    return redirect('customer_login')


