from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import SellerDocumentForm

@login_required
def upload(request):
    seller = request.user.seller
    if request.method == 'POST':
        form = SellerDocumentForm(request.POST, request.FILES, seller=request.user.seller)
        print(f"[DEBUG] Form is bound: {form.is_bound}")
        if form.is_valid():
            doc = form.save(commit=False)
            doc.seller = seller
            doc.save()
            messages.success(request, 'Document uploaded. Awaiting admin review.')
            return redirect('verification:list')
    else:
        form = SellerDocumentForm()
    return render(request, 'verification/upload.html', {'form': form})

@login_required
def list_docs(request):
    docs = request.user.seller.documents.order_by('-uploaded_at')
    return render(request, 'verification/list.html', {'docs': docs})
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import SellerDocumentForm
from .models import SellerDocument

@login_required
def documents_dashboard(request):
    seller = request.user.seller
    docs = seller.documents.order_by('-uploaded_at')

    # Determine if this is a re-upload
    if request.method == 'POST':
        doc_id = request.POST.get('doc_id')
        if doc_id:
            try:
                doc_instance = SellerDocument.objects.get(id=doc_id, seller=seller)
            except SellerDocument.DoesNotExist:
                messages.error(request, "Document not found.")
                return redirect('verification:dashboard')

            form = SellerDocumentForm(request.POST, request.FILES, instance=doc_instance, seller=seller)
        else:
            form = SellerDocumentForm(request.POST, request.FILES, seller=seller)

        if form.is_valid():
            new_doc = form.save(commit=False)
            new_doc.seller = seller
            new_doc.save()
            messages.success(request, 'Document uploaded. Awaiting admin review.')
            return redirect('verification:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SellerDocumentForm(seller=seller)

    return render(request, 'verification/dashboard.html', {
        'docs': docs,
        'form': form
    })
