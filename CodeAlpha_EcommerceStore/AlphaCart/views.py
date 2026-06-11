# AlphaCart/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Sum
from django.core.mail import EmailMessage # 🔥 NEW: Advance email handling for Reply-To
from django.conf import settings
from .models import Product, Order, OrderItem, Review, OTPCode
import json
import random

def get_user_by_identifier(identifier):
    try:
        if '@' in identifier: return User.objects.get(email=identifier)
        return User.objects.get(username=identifier)
    except User.DoesNotExist: return None

def product_list(request):
    products = Product.objects.all()
    search_query = request.GET.get('search')
    if search_query:
        products = products.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))
    return render(request, 'AlphaCart/product_list.html', {'products': products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = Review.objects.filter(product=product).order_by('-created_at')
    return render(request, 'AlphaCart/product_detail.html', {'product': product, 'reviews': reviews})

@login_required(login_url='login')
def add_review(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        rating_value = request.POST.get('rating')
        comment_value = request.POST.get('comment')
        if rating_value and comment_value:
            Review.objects.create(product=product, user=request.user, rating=int(rating_value), comment=comment_value.strip())
    return redirect('product_detail', pk=pk)

def add_to_cart(request, pk):
    cart = request.session.get('cart', {})
    cart[str(pk)] = cart.get(str(pk), 0) + 1
    request.session['cart'] = cart
    return redirect('view_cart')

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0
    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, pk=product_id)
        subtotal = product.price * quantity
        total_price += subtotal
        cart_items.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})
    coupon_code = request.session.get('coupon_code', None)
    discount = 0
    if coupon_code == 'ALPHANEW20' and total_price > 0:
        from decimal import Decimal
        discount = total_price * Decimal('0.20')
    final_total = total_price - discount
    context = {'cart_items': cart_items, 'total_price': total_price, 'discount': discount, 'final_total': final_total, 'coupon_code': coupon_code}
    return render(request, 'AlphaCart/cart.html', context)

def apply_coupon(request):
    if request.method == 'POST':
        code = request.POST.get('coupon_text', '').strip().upper()
        if code == 'ALPHANEW20': request.session['coupon_code'] = code
        else:
            if 'coupon_code' in request.session: del request.session['coupon_code']
    return redirect('view_cart')

def increase_quantity(request, pk):
    cart = request.session.get('cart', {})
    product_id = str(pk)
    if product_id in cart:
        cart[product_id] += 1
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('view_cart')

def decrease_quantity(request, pk):
    cart = request.session.get('cart', {})
    product_id = str(pk)
    if product_id in cart:
        if cart[product_id] > 1: cart[product_id] -= 1
        else: del cart[product_id]
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('view_cart')

def remove_from_cart(request, pk):
    cart = request.session.get('cart', {})
    product_id = str(pk)
    if product_id in cart:
        del cart[product_id]
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('view_cart')

@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'AlphaCart/my_orders.html', {'orders': orders})

def logout_view(request):
    auth_logout(request)
    return redirect('product_list')

# ----------------- AUTHENTICATION FLOWS (NO-REPLY ENFORCED) -----------------

def register_view(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        email = request.POST.get('email')
        pword = request.POST.get('password')
        if User.objects.filter(username=uname).exists() or User.objects.filter(email=email).exists():
            return render(request, 'AlphaCart/register.html', {'error': 'Username or Email already registered!'})
        user = User.objects.create_user(username=uname, email=email, password=pword)
        user.is_active = False
        user.save()
        
        otp_code = str(random.randint(100000, 999999))
        OTPCode.objects.create(email=email, code=otp_code, purpose='register')
        
        email_body = (
            f"Hello {uname},\n\n"
            f"Your account verification security key code is: {otp_code}\n\n"
            f"Please enter this code on the activation screen to activate your profile.\n\n"
            f"-------\n"
            f"⚠️ This is an auto-generated transactional email from an unmonitored mailbox. "
            f"Please do not reply to this message."
        )
        
        # 🔥 Strict No-Reply Implementation
        msg = EmailMessage(
            subject='[No-Reply] Verify Your AlphaCart Account',
            body=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[email],
            reply_to=['noreply@alphacart.com'] # Forcing replies into a void address
        )
        msg.send(fail_silently=False)
        
        request.session['registration_email'] = email
        return redirect('verify_otp')
    return render(request, 'AlphaCart/register.html')

def verify_otp(request):
    email = request.session.get('registration_email')
    if not email: return redirect('register')
    if request.method == 'POST':
        user_otp = request.POST.get('otp')
        otp_entry = OTPCode.objects.filter(email=email, code=user_otp, purpose='register').last()
        if otp_entry:
            user = User.objects.get(email=email)
            user.is_active = True
            user.save()
            auth_login(request, user)
            otp_entry.delete()
            return redirect('product_list')
        else:
            return render(request, 'AlphaCart/verify_otp.html', {'error': 'Invalid verification code!'})
    return render(request, 'AlphaCart/verify_otp.html', {'email': email})

def login_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        identifier = request.POST.get('identifier')
        user = get_user_by_identifier(identifier)
        if not user: return render(request, 'AlphaCart/login.html', {'error': 'Account not found!'})
        if action == 'login_password':
            password = request.POST.get('password')
            if user.check_password(password):
                if not user.is_active: return render(request, 'AlphaCart/login.html', {'error': 'Please verify email first!'})
                auth_login(request, user)
                return redirect('product_list')
            else:
                return render(request, 'AlphaCart/login.html', {'error': 'Invalid Password!'})
                
        elif action == 'request_otp':
            otp_code = str(random.randint(100000, 999999))
            OTPCode.objects.create(email=user.email, code=otp_code, purpose='login')
            
            email_body = (
                f"Hello,\n\n"
                f"Your security dynamic sign-in authentication code is: {otp_code}\n\n"
                f"-------\n"
                f"⚠️ This message is dispatched from an unmonitored no-reply service address. "
                f"Please do not reply to this message."
            )
            
            # 🔥 Strict No-Reply Implementation
            msg = EmailMessage(
                subject='[No-Reply] Secure Account Sign-In Key',
                body=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email],
                reply_to=['noreply@alphacart.com'] # Forcing replies into a void address
            )
            msg.send(fail_silently=False)
            
            return render(request, 'AlphaCart/login.html', {'identifier': identifier, 'otp_sent': True, 'msg': 'Secure OTP dispatched to your verified email id!'})
            
        elif action == 'login_otp':
            user_otp = request.POST.get('otp')
            otp_entry = OTPCode.objects.filter(email=user.email, code=user_otp, purpose='login').last()
            if otp_entry:
                auth_login(request, user)
                otp_entry.delete()
                return redirect('product_list')
            else:
                return render(request, 'AlphaCart/login.html', {'identifier': identifier, 'otp_sent': True, 'error': 'Invalid OTP Code entry!'})
    return render(request, 'AlphaCart/login.html')

@login_required(login_url='login')
def profile_view(request):
    user = request.user; msg = None; error = None
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_info':
            new_username = request.POST.get('username', '').strip()
            new_email = request.POST.get('email', '').strip()
            if new_username != user.username and User.objects.filter(username=new_username).exists(): error = "This username is already taken!"
            elif new_email != user.email and User.objects.filter(email=new_email).exists(): error = "This email is already registered!"
            else: user.username = new_username; user.email = new_email; user.save(); msg = "Profile updated successfully!"
        elif action == 'change_password':
            current_pword = request.POST.get('current_password'); new_pword = request.POST.get('new_password'); confirm_pword = request.POST.get('confirm_password')
            if not user.check_password(current_pword): error = "Current password incorrect!"
            elif new_pword != confirm_pword: error = "Passwords do not match!"
            elif len(new_pword) < 6: error = "Password too short!"
            else: user.set_password(new_pword); user.save(); auth_login(request, user); msg = "Password updated successfully!"
    return render(request, 'AlphaCart/profile.html', {'msg': msg, 'error': error})

@login_required(login_url='login')
def delete_account(request):
    if request.method == 'POST':
        request.user.delete(); auth_logout(request)
        return redirect('product_list')
    return redirect('profile')

@login_required(login_url='login')
def checkout_view(request):
    cart = request.session.get('cart', {})
    if not cart: return redirect('product_list')
    cart_items = []; total_price = 0
    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, pk=product_id)
        subtotal = product.price * quantity
        total_price += subtotal
        cart_items.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})
    coupon_code = request.session.get('coupon_code', None)
    discount = 0
    if coupon_code == 'ALPHANEW20' and total_price > 0:
        from decimal import Decimal
        discount = total_price * Decimal('0.20')
    final_total = total_price - discount
    if request.method == 'GET':
        context = {'cart_items': cart_items, 'total_price': total_price, 'discount': discount, 'final_total': final_total, 'coupon_code': coupon_code}
        return render(request, 'AlphaCart/checkout.html', context)
    elif request.method == 'POST':
        fname = request.POST.get('full_name'); pnumber = request.POST.get('phone_number'); addr = request.POST.get('shipping_address'); city_val = request.POST.get('city'); pin = request.POST.get('pincode'); pmethod = request.POST.get('payment_method', 'COD')
        order = Order.objects.create(user=request.user, total_price=final_total, is_completed=True, full_name=fname, phone_number=pnumber, shipping_address=addr, city=city_val, pincode=pin, payment_method=pmethod, status='Processing')
        for item in cart_items: OrderItem.objects.create(order=order, product=item['product'], price=item['product'].price, quantity=item['quantity'])
        request.session['cart'] = {}
        if 'coupon_code' in request.session: del request.session['coupon_code']
        return render(request, 'AlphaCart/order_success.html', {'order': order})

# ----------------- ADMIN DASHBOARD VIEWS -----------------

@user_passes_test(lambda u: u.is_staff, login_url='login')
def admin_dashboard(request):
    total_revenue = Order.objects.filter(is_completed=True).aggregate(Sum('total_price'))['total_price__sum'] or 0
    total_orders = Order.objects.count(); total_products = Product.objects.count(); total_reviews = Review.objects.count()
    recent_orders = Order.objects.all().order_by('-created_at')[:20] 
    products_list = Product.objects.all()
    product_names = [p.title for p in products_list]; product_stocks = [p.stock for p in products_list]
    context = {'total_revenue': float(total_revenue), 'total_orders': total_orders, 'total_products': total_products, 'total_reviews': total_reviews, 'recent_orders': recent_orders, 'products_list': products_list, 'product_names_json': json.dumps(product_names), 'product_stocks_json': json.dumps(product_stocks)}
    return render(request, 'AlphaCart/admin_dashboard.html', context)

@user_passes_test(lambda u: u.is_staff, login_url='login')
def add_product(request):
    if request.method == 'POST':
        title = request.POST.get('title'); description = request.POST.get('description'); price = request.POST.get('price'); stock = request.POST.get('stock'); image = request.FILES.get('image')
        if title and price:
            Product.objects.create(title=title, description=description, price=price, stock=stock, image=image)
            return redirect('admin_dashboard')
    return render(request, 'AlphaCart/add_product.html')

@user_passes_test(lambda u: u.is_staff, login_url='login')
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk); product.delete()
    return redirect('admin_dashboard')

@user_passes_test(lambda u: u.is_staff, login_url='login')
def update_order_status(request, pk):
    if request.method == 'POST':
        order = get_object_or_404(Order, pk=pk)
        new_status = request.POST.get('status')
        if new_status:
            order.status = new_status
            order.save()
    return redirect('admin_dashboard')