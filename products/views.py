from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import SellerProductForm
from .models import SellerProduct
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.contrib.admin.views.decorators import staff_member_required

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import SellerProductForm
from .models import SellerProduct

def seller_approved(user):
    try:
        approved = user.seller.status == 'approved'
        return approved
    except Exception as e:
        return False

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import SellerProductForm
from .models import SellerProduct

@login_required
def create(request):
    seller = request.user.seller

    # Check if seller and documents are approved
    is_approved = seller_approved(request.user)
    if not is_approved:
        messages.warning(request, "Your seller account or documents are not approved yet. You cannot add products.")

    # Fetch all approved products for the dropdown
    approved_products = SellerProduct.objects.filter(
        seller=seller,
        status=SellerProduct.Status.APPROVED
    )

    if request.method == 'POST':
        if not is_approved:
            messages.warning(request, "Your seller account or documents are not approved yet. You cannot add products.")
            form = SellerProductForm(seller=seller)  # Empty form, can't submit
        else:
            form = SellerProductForm(request.POST, request.FILES, seller=seller)

            if form.is_valid():
                obj = form.save(commit=False)
                obj.seller = seller

                # Prepend seller ID to SKU
                original_sku = form.cleaned_data.get('sku', '')
                obj.sku = f"{seller.id}-{original_sku}"

                # Assign selected approved product from dropdown
                selected_product_id = request.POST.get('already_listed_product')
                if selected_product_id:
                    try:
                        selected_product = SellerProduct.objects.get(
                            id=selected_product_id,
                            seller=seller,
                            status=SellerProduct.Status.APPROVED
                        )
                        obj.already_listed_product = selected_product
                    except SellerProduct.DoesNotExist:
                        obj.already_listed_product = None
                else:
                    obj.already_listed_product = None

                obj.save()
                messages.success(request, "Product submitted. Awaiting admin approval.")
                return redirect('products:list')
            else:
                messages.error(request, "Please correct the errors below.")
    else:
        form = SellerProductForm(seller=seller)

    return render(request, 'products/create.html', {
        'form': form,
        'approved': is_approved,
        'approved_products': approved_products,
    })


@login_required
def list_products(request):
    qs = SellerProduct.objects.filter(seller=request.user.seller).order_by('-created_at')
    paginator = Paginator(qs, 10)  # 10 products per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, 'products/list.html', {'products': page_obj})


@login_required
@require_POST
def update_stock(request, product_id):
    try:
        prod = SellerProduct.objects.get(id=product_id, seller=request.user.seller)
    except SellerProduct.DoesNotExist:
        messages.error(request, "Product not found.")
        return redirect('products:list')

    try:
        new_stock = int(request.POST.get("stock"))
        if new_stock < 0:
            messages.error(request, "Stock cannot be negative.")
        else:
            prod.stock = new_stock
            prod.save()
            messages.success(request, f"Stock updated for {prod.sku}.")
    except (TypeError, ValueError):
        messages.error(request, "Invalid stock value.")

    return redirect('products:list')


@staff_member_required
def admin_product_list(request):
    qs = SellerProduct.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status')
    if status_filter:
        qs = qs.filter(status=status_filter)

    paginator = Paginator(qs, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Collect images for each product
    for product in page_obj:
        product.images = [img for img in [
            product.main_image,
            product.image1,
            product.image2,
            product.image3,
            product.image4,
            product.image5,
            product.image6
        ] if img]

    return render(request, "products/admin/product_list.html", {
        "products": page_obj,
        "status_filter": status_filter,
    })


@staff_member_required
def admin_product_update_status(request, product_id, action):
    try:
        product = SellerProduct.objects.get(id=product_id)
    except SellerProduct.DoesNotExist:
        messages.error(request, "Product not found.")
        return redirect('products:admin_product_list')

    if action == "approve":
        product.status = SellerProduct.Status.APPROVED
        messages.success(request, f"{product.title} approved.")
    elif action == "reject":
        product.status = SellerProduct.Status.REJECTED
        messages.success(request, f"{product.title} rejected.")

    product.save()
    return redirect('products:admin_product_list')


from django.shortcuts import render, get_object_or_404
from .models import SellerProduct
from django.contrib.auth.decorators import login_required

@login_required
def product_detail(request, pk):
    product = get_object_or_404(SellerProduct, pk=pk)

    # Collect all images
    images = [img for img in [
        product.main_image,
        product.image1,
        product.image2,
        product.image3,
        product.image4,
        product.image5,
        product.image6
    ] if img]

    # Prepare extended product info
    if product.already_listed_product:
        extended_product_info = {
            'title': product.already_listed_product.title,
            'sku': product.already_listed_product.sku,
            'size': product.already_listed_product.size or '---'
        }
    else:
        extended_product_info = {
            'title': '---',
            'sku': '---',
            'size': '---'
        }

    return render(request, 'products/product_detail.html', {
        'product': product,
        'images': images,
        'extended_product': extended_product_info
    })
@staff_member_required
def admin_product_update_live(request, product_id, action):
    product = get_object_or_404(SellerProduct, id=product_id)

    if action == 'enable':
        product.live_on_main = True
        messages.success(request, f"{product.title} is now live on main page.")
    elif action == 'disable':
        product.live_on_main = False
        messages.success(request, f"{product.title} is removed from main page.")

    product.save()
    return redirect('products:admin_product_list')