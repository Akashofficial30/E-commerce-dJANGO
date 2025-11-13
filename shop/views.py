from django.shortcuts import render

# Create your views here.
# shop/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, F
from .models import Product, Collection, CartItem, Order
from .forms import ContactForm
from decimal import Decimal
from django.contrib import messages

def home(request):
    featured = Product.objects.filter(available=True)[:8]
    return render(request, "shop/home.html", {"featured": featured})

def collection_list(request):
    collections = Collection.objects.all()
    return render(request, "shop/collections.html", {"collections": collections})

def collection_detail(request, slug):
    coll = get_object_or_404(Collection, slug=slug)
    products = coll.products.filter(available=True)
    return render(request, "shop/catalog.html", {"collection": coll, "products": products})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, "shop/product_detail.html", {"product": product})

def _get_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, available=True)
    session_key = _get_session_key(request)
    item, created = CartItem.objects.get_or_create(session_key=session_key, product=product)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f"Added {product.title} to cart.")
    return redirect("shop:product_detail", slug=product.slug)

def view_cart(request):
    session_key = _get_session_key(request)
    items = CartItem.objects.filter(session_key=session_key).select_related("product")
    total = sum((item.line_total() for item in items), Decimal(0))
    return render(request, "shop/cart.html", {"items": items, "total": total})

def checkout(request):
    session_key = _get_session_key(request)
    items = CartItem.objects.filter(session_key=session_key)
    total = sum((item.line_total() for item in items), Decimal(0))
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        address = request.POST.get("address")
        order = Order.objects.create(name=name, email=email, address=address, total=total)
        # clear cart
        items.delete()
        messages.success(request, "Order placed (demo).")
        return redirect("shop:home")
    return render(request, "shop/checkout.html", {"items": items, "total": total})

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            # Here you would send email or save message
            messages.success(request, "Thanks — we received your message.")
            return redirect("shop:home")
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})
