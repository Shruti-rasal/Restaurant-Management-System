from django.contrib import admin
from django.urls import path,include
from Base_App.views import *
urlpatterns = [
    path('', Home_view,name="Home_view"),
    path('about/', About_view,name="About_view"),
    path('menu/', Menu_view,name="Menu_view"),
    path('bookatable', Book_table_view,name="Book_table_view"),
    path('feedback', feedback,name="feedback"),
    path('login/',customer_login, name='customer_login'),
    path('register/', customer_register, name='customer_register'),
    path('dashboard/', customer_dashboard, name='customer_dashboard'),
    path('logout/', customer_logout, name='logout'),  
    path('edit_profile/', edit_profile, name='edit_profile'),
    path('change_password/', change_password, name='change_password'),
    path('cancel_booking/<int:booking_id>/', cancel_booking, name='cancel_booking'),
    path('cart/', cart_view, name='cart'),
    path('addtocart/<int:item_id>/', addtocart, name='addtocart'),
    path('place-order/', place_order, name='place_order'),
    path('remove-cart-item/<int:cart_id>/', remove_cart_item, name='remove_cart_item'),
    path('increase-cart-item/<int:cart_id>/', increase_cart_item, name='increase_cart_item'),
    path('decrease-cart-item/<int:cart_id>/', decrease_cart_item, name='decrease_cart_item'),
    path('confirm_payment/',confirm_payment, name='confirm_payment'),
    path('payment/', payment_page, name='payment_page'),

]