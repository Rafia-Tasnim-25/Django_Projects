from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .models import Receipt


def _parse_receipt_data(post_data):
    name = (post_data.get("name") or "").strip()
    price = float(post_data.get("price"))
    quantity = int(post_data.get("quantity"))
    total = price * quantity
    return name, price, quantity, total


@login_required(login_url="/login/")
def receipts(request):
    if request.method == "POST":
        try:
            name, price, quantity, total = _parse_receipt_data(request.POST)
            Receipt.objects.create(
                name=name,
                price=price,
                quantity=quantity,
                total=total,
            )
            messages.success(request, "Receipt added.")
        except (TypeError, ValueError):
            messages.error(request, "Please enter a valid name, price, and quantity.")
        return redirect("/")

    queryset = Receipt.objects.all()
    search = request.GET.get("search")
    if search:
        queryset = queryset.filter(name__icontains=search)

    total_sum = sum(receipt.total for receipt in queryset)
    context = {"receipts": queryset, "total_sum": total_sum}
    return render(request, "receipts.html", context)


@login_required(login_url="/login/")
def update_receipt(request, id):
    receipt = get_object_or_404(Receipt, id=id)

    if request.method == "POST":
        try:
            name, price, quantity, total = _parse_receipt_data(request.POST)
            receipt.name = name
            receipt.price = price
            receipt.quantity = quantity
            receipt.total = total
            receipt.save()
            messages.success(request, "Receipt updated.")
            return redirect("/")
        except (TypeError, ValueError):
            messages.error(request, "Please enter a valid name, price, and quantity.")

    context = {"receipt": receipt}
    return render(request, "update_receipts.html", context)


@login_required(login_url="/login/")
def delete_receipt(request, id):
    receipt = get_object_or_404(Receipt, id=id)
    receipt.delete()
    messages.success(request, "Receipt deleted.")
    return redirect("/")


def login_page(request):
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        if not User.objects.filter(username=username).exists():
            messages.error(request, "Username not found")
            return redirect("/login/")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("receipts")

        messages.error(request, "Wrong Password")
        return redirect("/login/")

    return render(request, "login.html")


def register_page(request):
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""

        if not username or not password:
            messages.error(request, "Username and password are required.")
            return redirect("/register/")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username is taken")
            return redirect("/register/")

        user = User.objects.create_user(username=username, password=password)
        messages.success(request, "Account created")
        return redirect("/login/")

    return render(request, "register.html")


def custom_logout(request):
    logout(request)
    return redirect("login")


@login_required(login_url="/login/")
def pdf(request):
    if request.method == "POST":
        try:
            name, price, quantity, total = _parse_receipt_data(request.POST)
            Receipt.objects.create(
                name=name,
                price=price,
                quantity=quantity,
                total=total,
            )
            messages.success(request, "Receipt added.")
        except (TypeError, ValueError):
            messages.error(request, "Please enter a valid name, price, and quantity.")
        return redirect("pdf")

    queryset = Receipt.objects.all()
    search = request.GET.get("search")
    if search:
        queryset = queryset.filter(name__icontains=search)

    total_sum = sum(receipt.total for receipt in queryset)
    context = {"receipts": queryset, "total_sum": total_sum}
    return render(request, "pdf.html", context)