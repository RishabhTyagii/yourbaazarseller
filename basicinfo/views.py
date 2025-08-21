from django.shortcuts import render
# from.models import nav_image, footer, social_media, contact_us
from django.contrib.auth.decorators import login_required
# accounts/views.py
from django.shortcuts import render, redirect
# from .models import Customer
from basicinfo.models import contact_us
from django.core.mail import send_mail
import random
from django.contrib.auth import logout
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.timezone import localtime
from django.conf import settings

from django.utils.crypto import get_random_string


from django.contrib.auth import get_user_model
import time
from django.contrib.auth.decorators import user_passes_test

from django.db.models import Q


from django.core.paginator import Paginator
from django.shortcuts import render
from .models import contact_us
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from django.db.models import Sum, Count, F, Q, Avg
from django.utils import timezone
from datetime import datetime, timedelta
import logging
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth, ExtractWeekDay
# from django.core.paginator import Paginator

from django.db.models import Q
from django.shortcuts import render, redirect
from .models import contact_us, Seller   # Seller ko import karna na bhoolna

def contactus(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        seller_instance = None
        if request.user.is_authenticated:  
            try:
                seller_instance = Seller.objects.get(user=request.user)
            except Seller.DoesNotExist:
                seller_instance = None

        # Save the contact information to the database
        contact_entry = contact_us(
            seller=seller_instance,
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message
        )
        contact_entry.save()

        # After saving redirect to dashboard or success page
        return redirect('basicinfo:view_profile')   # redirect better hai render se

    return render(request, 'basicinfo/contactus/contact_us.html')


@login_required
def contact_query_list(request):
    search_query = request.GET.get('q', '')
    queries = contact_us.objects.all()

    if search_query:
        queries = queries.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(subject__icontains=search_query)
        )

    paginator = Paginator(queries.order_by('-created_at'), 12)  # 12 queries per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'accounts/contact_query_list.html', {
        'page_obj': page_obj,
        'search_query': search_query,
    })
    
    
@require_POST
@login_required
def toggle_query_status(request):
    query_id = request.POST.get('id')
    try:
        query = contact_us.objects.get(id=query_id)
        query.is_resolved = not query.is_resolved
        query.save()

        return JsonResponse({
            'success': True,
            'is_resolved': query.is_resolved,  # ✅ boolean bhej rahe hain
            'new_status_display': "✅ Resolved" if query.is_resolved else "❌ Unresolved"
        })
    except contact_us.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Query not found'})


    
from django.utils.timezone import localtime
from django.contrib.auth.decorators import login_required
from .models import contact_us, Seller  # apne models ke hisaab se import adjust karo

@login_required
def view_profile(request):
    user = request.user  

    # Seller instance lelo jo is user se linked hai
    try:
        seller = Seller.objects.get(user=user)
    except Seller.DoesNotExist:
        seller = None  

    # Contact queries filter karo seller ke hisaab se
    user_queries = []
    if seller:
        user_queries = contact_us.objects.filter(seller=seller).order_by('-id')  

    # Member since (seller created date ya user date_joined se)
    join_date = None
    if seller and seller.created_at:   # agar seller model mein created_at field hai
        join_date = localtime(seller.created_at).strftime('%d %B %Y')
    else:
        join_date = localtime(user.date_joined).strftime('%d %B %Y')

    context = {
        'user': user,
        'member_since': join_date,
        'user_queries': user_queries
    }
    return render(request, 'accounts/view_profile.html', context)
def about_us(request):
    return render(request, 'basicinfo/about_us/about_us.html', {
        
        # Add any dynamic data here if needed
    })
    
    
def privacy_policy(request):
    return render(request, 'basicinfo/Privacy_Policy/Privacy_Policy.html', {
        # Add any dynamic data here if needed
    })