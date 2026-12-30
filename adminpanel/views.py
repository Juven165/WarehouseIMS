from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import F, Q
from staff.forms import AddProductForm, AddCategoryForm, AddSupplierForm
from staff.models import Product, StockTransaction, Category, Supplier, Notification
from accounts.models import Profile, CustomUser
from accounts.forms import ProfileForm
from datetime import datetime

User = get_user_model()

@staff_member_required
def admin_dashboard(request):
    # admin role
    if getattr(request.user, 'role', None) != 'admin':
        from django.contrib import messages
        from django.shortcuts import redirect
        messages.error(request, 'Access denied.')
        return redirect('login')

    total_products = Product.objects.count()
    total_users = User.objects.count()
    total_staff = User.objects.filter(role='staff').count()
    total_supplier = User.objects.filter(role='supplier').count()
    pending_approvals = StockTransaction.objects.filter(status='Pending').count()

    low_stock_count = Product.objects.filter(
        current_stock__lte=F('low_stock')
    ).count()

    recent_transactions = (
        StockTransaction.objects
        .select_related('product', 'staff', 'supplier')
        .order_by('-transaction_date')[:10]
    )

    recent_users = (
        User.objects
        .order_by('-date_joined')[:8]
    )

    context = {
        'total_products': total_products,
        'total_users': total_users,
        'total_staff': total_staff,
        'total_supplier': total_supplier,
        'pending_approvals': pending_approvals,
        'low_stock_count': low_stock_count,
        'recent_transactions': recent_transactions,
        'recent_users': recent_users,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)

@staff_member_required
def delete_transactions(request, trans_id):
    obj = get_object_or_404(StockTransaction, id=trans_id)
    obj.delete()
    messages.success(request, 'Transaction deleted.')
    return redirect('admin_dashboard')

@staff_member_required
def view_transactions(request, trans_id):
    transactions = get_object_or_404(StockTransaction, id=trans_id)

    return render(request, 'admin/transaction_detail.html', {'transactions': transactions})

@staff_member_required
def user_list(request):
    query = request.GET.get('q', '').strip()
    role = request.GET.get('role', '').strip()

    users = User.objects.all().select_related('profile').order_by('-date_joined')

    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    if role:
        users = users.filter(role=role)

    return render(request, 'admin/user_list.html', {
        'users': users,
        'query': query,
        'selected_role': role,
    })

@staff_member_required
def activate(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if user.is_superuser or user.role == 'admin':
        messages.error(request, 'You cannot modify an administrator account.')
        return redirect('user_list')

    if user == request.user:
        messages.error(request, 'You cannot activate/deactivate your own account.')
        return redirect('user_list')

    user.is_active = True
    user.save()
    messages.success(request, f'"{user.username}" is now active.')
    return redirect('user_list')


@staff_member_required
def deactivate(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if user.is_superuser or user.role == 'admin':
        messages.error(request, 'You cannot modify an administrator account.')
        return redirect('user_list')

    if user == request.user:
        messages.error(request, 'You cannot deactivate your own account.')
        return redirect('user_list')

    user.is_active = False
    user.save()
    messages.warning(request, f'"{user.username}" has been deactivated.')
    return redirect('user_list')

@staff_member_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if user.is_superuser:
        messages.error(request, 'You cannot delete an administrator account.')
        return redirect('user_list')

    user.delete()
    messages.success(request, f"{user.username} deleted successfully!")
    return redirect('user_list')

@staff_member_required  # or @login_required
def product_list(request):
    products = Product.objects.select_related('category', 'supplier').order_by('-created_at')
    categories = Category.objects.filter(is_active=True).order_by('name')

    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    status = request.GET.get('status', '').strip()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(sku__icontains=query) |
            Q(description__icontains=query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    if status == 'in_stock':
        products = products.filter(current_stock__gt=F('low_stock'))
    elif status == 'low_stock':
        products = products.filter(
            current_stock__gt=0,
            current_stock__lte=F('low_stock')
        )
    elif status == 'out_of_stock':
        products = products.filter(current_stock=0)

    return render(request, 'admin/product_list.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'selected_status': status,
    })

@staff_member_required
def product_details(request, pk):
    product = get_object_or_404(Product, pk=pk)

    return render(request, 'admin/product_details.html', {'product': product})


@staff_member_required
def add_product(request):
    if request.method == "POST":
        form = AddProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            messages.success(request, f"{product.name} added successfully!")
            return redirect('product_list')
    else:
        form = AddProductForm()
    return render(request, 'admin/add_product.html', {'form': form})

@staff_member_required
def category_list(request):
    category = Category.objects.all()
    product = Product.objects.all()

    return render(request, 'admin/category.html', {
        'category': category,
        'product': product,
    })

@staff_member_required
def category_details(request, pk):
    category = get_object_or_404(Category, pk=pk)

    return render(request, 'admin/category_details.html', {'category': category})

@staff_member_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)

    category.delete()
    messages.success(request, f"Category {category.name} deleted successfully!")
    return redirect('category_list')

@staff_member_required
def add_category(request):
    if request.method == 'POST':
        form = AddCategoryForm(request.POST)
        if form.is_valid:
            category = form.save()
            messages.success(request, f'Category {category.name} added successfully!')
            return redirect('category_list')
    else:
        form = AddProductForm()
    return render(request, 'admin/add_category.html', {'form': form})

@staff_member_required
def supplier_list(request):
    suppliers = Supplier.objects.all().order_by('name')

    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    if query:
        suppliers = suppliers.filter(
            Q(name__icontains=query) |
            Q(contact_person__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query)
        )

    if status == 'active':
        suppliers = suppliers.filter(is_active=True)
    elif status == 'inactive':
        suppliers = suppliers.filter(is_active=False)

    return render(request, 'admin/supplier_list.html', {
        'suppliers': suppliers,
        'query': query,
        'selected_status': status,
    })

@staff_member_required
def add_supplier(request):
    if request.method == 'POST':
        form = AddSupplierForm(request.POST)
        if form.is_valid:
            supplier = form.save()
            messages.success(request, f"{supplier.name} added successfully!")
            return redirect('supplier_list')
    else:
        form = AddSupplierForm()
    return render(request, 'admin/add_supplier.html', {'form': form })

@staff_member_required
def supplier_details(request, supplier_id):
    suppliers = get_object_or_404(Supplier, id=supplier_id)
    return render(request, 'admin/supplier_details.html', {'supplier': suppliers})

@staff_member_required
def stock_transactions(request):
    transactions = (
        StockTransaction.objects
        .select_related('product', 'supplier', 'staff')
        .order_by('-transaction_date')
    )

    query = request.GET.get('q', '').strip()
    transaction_type = request.GET.get('transaction_type', '').strip()
    status = request.GET.get('status', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if query:
        transactions = transactions.filter(
            Q(product__name__icontains=query) |
            Q(product__sku__icontains=query) |
            Q(new_product_name__icontains=query) |
            Q(reference_no__icontains=query)
        )

    if transaction_type:
        transactions = transactions.filter(transaction_type=transaction_type)

    if status:
        transactions = transactions.filter(status=status)

    if date_from:
        try:
            start = datetime.strptime(date_from, '%Y-%m-%d')
            transactions = transactions.filter(transaction_date__date__gte=start.date())
        except ValueError:
            pass

    if date_to:
        try:
            end = datetime.strptime(date_to, '%Y-%m-%d')
            transactions = transactions.filter(transaction_date__date__lte=end.date())
        except ValueError:
            pass

    return render(request, 'admin/stock_transactions.html', {
        'transactions': transactions,
        'query': query,
        'selected_type': transaction_type,
        'selected_status': status,
        'date_from': date_from,
        'date_to': date_to,
    })

@staff_member_required
def view_transaction_details(request, transaction_id):
    transactions = get_object_or_404(StockTransaction, pk=transaction_id)
    return render(request, 'admin/view_transactions_details.html', {
        'transactions': transactions
    })

@staff_member_required
def pending_approvals(request):
    approvals = (
        StockTransaction.objects
        .filter(status='Pending')
        .select_related('supplier', 'product', 'staff')
        .order_by('-transaction_date')
    )

    query = request.GET.get('q', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if query:
        approvals = approvals.filter(
            Q(product__name__icontains=query) |
            Q(product__sku__icontains=query) |
            Q(new_product_name__icontains=query) |
            Q(supplier__name__icontains=query) |
            Q(reference_no__icontains=query)
        )

    if date_from:
        try:
            start = datetime.strptime(date_from, '%Y-%m-%d')
            approvals = approvals.filter(
                transaction_date__date__gte=start.date()
            )
        except ValueError:
            pass

    if date_to:
        try:
            end = datetime.strptime(date_to, '%Y-%m-%d')
            approvals = approvals.filter(
                transaction_date__date__lte=end.date()
            )
        except ValueError:
            pass

    return render(request, 'admin/pending_approvals.html', {
        'approvals': approvals,
        'query': query,
        'date_from': date_from,
        'date_to': date_to,
    })

@staff_member_required
def approve_transaction(request, transaction_id):
    transaction = get_object_or_404(
        StockTransaction,
        id=transaction_id,
        status='Pending'
    )

    if not transaction.product:
        messages.error(
            request,
            f'Cannot approve "{transaction.new_product_name or "this delivery"}". '
            'Create/link the product first, then approve again.'
        )
        return redirect('pending_approvals')

    product = transaction.product
    product.current_stock += transaction.quantity
    product.save()

    transaction.status = 'Approved'
    transaction.staff = request.user
    transaction.save()

    messages.success(request, f'"{product.name}" approved successfully.')
    return redirect('pending_approvals')


@staff_member_required
def reject_transaction(request, transaction_id):
    transaction = get_object_or_404(
        StockTransaction,
        id=transaction_id,
        status='Pending'
    )

    transaction.status = 'Rejected'
    transaction.staff = request.user
    transaction.save()

    name = (
        transaction.product.name
        if transaction.product
        else (transaction.new_product_name or 'Delivery')
    )
    messages.warning(request, f'"{name}" has been rejected.')
    return redirect('pending_approvals')

@staff_member_required
def view_transaction(request, transaction_id):
    transaction = get_object_or_404(StockTransaction, pk=transaction_id)
    return render(request, 'admin/approvals_details.html', {'transaction': transaction})

@staff_member_required
def report(request):
    reports = (
        StockTransaction.objects
        .select_related('product', 'staff', 'supplier')
        .order_by('-transaction_date')
    )

    query = request.GET.get('q', '').strip()
    transaction_type = request.GET.get('transaction_type', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if query:
        reports = reports.filter(
            Q(product__name__icontains=query) |
            Q(product__sku__icontains=query) |
            Q(supplier__name__icontains=query) |
            Q(reference_no__icontains=query)
        )

    if transaction_type:
        reports = reports.filter(transaction_type=transaction_type)

    if date_from:
        try:
            start = datetime.strptime(date_from, '%Y-%m-%d')
            reports = reports.filter(transaction_date__date__gte=start.date())
        except ValueError:
            pass

    if date_to:
        try:
            end = datetime.strptime(date_to, '%Y-%m-%d')
            reports = reports.filter(transaction_date__date__lte=end.date())
        except ValueError:
            pass

    return render(request, 'admin/reports.html', {
        'reports': reports,
        'query': query,
        'selected_type': transaction_type,
        'date_from': date_from,
        'date_to': date_to,
    })

@staff_member_required
def reports_details(request,  report_id):
    report = get_object_or_404(StockTransaction, id=report_id)
    return render(request, 'admin/report_details.html', {'report': report})

@staff_member_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        forms = ProfileForm(request.POST, request.FILES, instance=profile)
        if forms.is_valid():
            forms.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('admin_profile')
    else:
        forms = ProfileForm(instance=profile)
    return render(request, 'admin/profile.html', {
        'forms': forms,
        'profile': profile,
    })

@staff_member_required
def notification(request):
    notifications = Notification.objects.filter(
        recipient = request.user
    ).order_by('-created_at')
    
    unread_notif = notifications.filter(is_read=False).count

    return render(request, 'admin/notification.html', {
        'notifications': notifications,
        'unread_notif': unread_notif
    })

@staff_member_required
def mark_as_read(request, notif_id):
    notification = get_object_or_404(Notification, pk=notif_id, recipient=request.user)

    notification.is_read = True
    notification.save()

    return redirect('notification')

@staff_member_required
def mark_all_as_read(request):
    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('notification')

@staff_member_required
def recent_activity(request):
    role_filter = request.GET.get('role', '')
    q = request.GET.get('q', '').strip()

    users = CustomUser.objects.all().order_by('-date_joined')

    if role_filter:
        users = users.filter(role=role_filter)

    if q:
        users = users.filter(
            Q(email__icontains=q) |
            Q(username__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q)
        )

    context = {
        'users': users,
        'role_filter': role_filter,
        'q': q,
        'total_count': users.count(),
    }
    return render(request, 'admin/recent_activity.html', context)

