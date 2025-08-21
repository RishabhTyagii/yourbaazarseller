from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import SellerOrderForm
from .models import SellerOrder
from django.shortcuts import render, get_object_or_404
from products.models import SellerProduct

from django.core.paginator import Paginator

@login_required
def list_orders(request):
    qs = SellerOrder.objects.filter(seller=request.user.seller).order_by('-created_at')
    paginator = Paginator(qs, 20)  # 20 orders per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, 'orders/list.html', {'page_obj': page_obj})

from wallet.views import update_wallet  # ensure ye import upar hai

@login_required
def add_order(request):
    if request.method == 'POST':
        form = SellerOrderForm(request.POST)
        if form.is_valid():
            sku = form.cleaned_data['sku']
            qty = form.cleaned_data['qty'] or 1
            
            bank_account_or_upi = form.cleaned_data.get('bank_account_or_upi')
            transaction_number = form.cleaned_data.get('transaction_number')

            try:
                prod = SellerProduct.objects.get(sku=sku, status='approved')
            except SellerProduct.DoesNotExist:
                messages.error(request, 'Invalid SKU or product not approved.')
                return render(request, 'orders/add.html', {'form': form})

            if prod.stock < qty:
                messages.error(request, f"Not enough stock for {sku}. Current stock: {prod.stock}")
                return render(request, 'orders/add.html', {'form': form})

            obj = SellerOrder(
                seller=prod.seller,
                sku=sku,
                product_title=prod.title,
                qty=qty,
                price=prod.price,
                order_id=form.cleaned_data['order_id'],
                status=form.cleaned_data['status'],
                payment_method=form.cleaned_data['payment_method'],
                customer_name=form.cleaned_data['customer_name'],
                customer_email=form.cleaned_data['customer_email'],
                customer_phone=form.cleaned_data['customer_phone'],
                customer_address=form.cleaned_data['customer_address'],
            )
            obj.save()

            prod.stock -= qty
            prod.save()

            # ✅ Wallet update with transaction including bank/UPI and transaction number
            if obj.status == "delivered":
                update_wallet(obj, bank_account_or_upi=bank_account_or_upi, transaction_number=transaction_number)

            messages.success(request, f"Order created for SKU {sku}. Stock reduced by {qty}.")
            return redirect('orders:add')
    else:
        form = SellerOrderForm()
    return render(request, 'orders/add.html', {'form': form})
# orders/views.py
@login_required
def order_detail(request, pk):
    try:
        order = SellerOrder.objects.get(pk=pk)
    except SellerOrder.DoesNotExist:
        messages.error(request, "Order not found.")
        return redirect("orders:list")

    return render(request, "orders/detail.html", {"order": order})


@login_required
def order_invoice(request, pk):
    order = get_object_or_404(SellerOrder, pk=pk)

    # Agar order ke related items hain (many-to-many ya ForeignKey)
    items = getattr(order, "items", None)

    subtotal = 0
    if items and items.exists():
        subtotal = sum([item.get_total_price() for item in items.all()])
    else:
        # single product order
        subtotal = order.qty * order.price

    shipping = 50  # Example: flat charge
    grand_total = subtotal + shipping

    return render(request, "orders/invoice.html", {
        "order": order,
        "subtotal": subtotal,
        "shipping": shipping,
        "grand_total": grand_total,
    })
