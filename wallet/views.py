from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import SellerWallet, WalletTransaction
from .forms import WalletUpdateForm


def update_wallet(order, bank_account_or_upi=None, transaction_number=None):
    wallet, created = SellerWallet.objects.get_or_create(seller=order.seller)
    amount = order.qty * order.price

    if order.payment_method == 'cod':
        wallet.cod_balance += amount
    else:
        wallet.online_balance += amount

    wallet.total_balance = wallet.cod_balance + wallet.online_balance
    wallet.save()

    # Transaction create with new fields
    WalletTransaction.objects.create(
        wallet=wallet,
        transaction_type='add',
        payment_type=order.payment_method,
        amount=amount,
        remark=f"Order #{order.order_id} | {order.product_title} x {order.qty}",
        bank_account_or_upi=bank_account_or_upi,
        transaction_number=transaction_number
    )


@login_required
def wallet_view(request):
    seller = getattr(request.user, 'seller', None)
    wallet, _ = SellerWallet.objects.get_or_create(seller=seller)

    return render(request, 'wallet/wallet.html', {
        'wallet': wallet,
    })


from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .forms import WalletUpdateForm
from .models import SellerWallet, WalletTransaction

@staff_member_required
def admin_wallet_update(request):
    form = WalletUpdateForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        seller = form.cleaned_data["seller"]
        amount = form.cleaned_data["amount"]
        ptype = form.cleaned_data["payment_type"]
        transaction_type = form.cleaned_data["transaction_type"]
        remark = form.cleaned_data["remark"]

        wallet, _ = SellerWallet.objects.get_or_create(seller=seller)

        # Add/Deduct logic
        if transaction_type == "add":
            if ptype == "cod":
                wallet.cod_balance += amount
            elif ptype == "online":
                wallet.online_balance += amount
            else:  # total
                wallet.cod_balance += amount
                wallet.online_balance += amount
        else:  # deduct
            if ptype == "cod":
                wallet.cod_balance = max(wallet.cod_balance - amount, 0)
            elif ptype == "online":
                wallet.online_balance = max(wallet.online_balance - amount, 0)
            else:  # total
                wallet.cod_balance = max(wallet.cod_balance - amount, 0)
                wallet.online_balance = max(wallet.online_balance - amount, 0)

        # Recalculate total
        wallet.total_balance = wallet.cod_balance + wallet.online_balance
        wallet.save()
        bank_account_or_upi = form.cleaned_data["bank_account_or_upi"]
        transaction_number = form.cleaned_data["transaction_number"]
        # Save transaction
        WalletTransaction.objects.create(
            wallet=wallet,
            transaction_type=transaction_type,
            payment_type=ptype,
            amount=amount,
            remark=remark,
            bank_account_or_upi=bank_account_or_upi,
            transaction_number=transaction_number
        )

        messages.success(request, f"Transaction added & wallet updated for {seller.user.username}")
        return redirect("wallet:admin_wallet_update")

    return render(request, "wallet/admin_wallet_update.html", {"form": form})



from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import WalletTransaction

@login_required
def seller_wallet_history(request):
    seller = request.user.seller  # seller linked with user
    transactions = WalletTransaction.objects.filter(wallet__seller=seller).order_by("-created_at")
    wallet = getattr(seller, "wallet", None)

    # --- Pagination ---
    paginator = Paginator(transactions, 12)  # 12 transactions per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "wallet/seller_wallet_history.html", {
        "wallet": wallet,
        "page_obj": page_obj,
    })
