from django.shortcuts import render, redirect, get_object_or_404
from .models import Member, Loan, LoanInterest
from .forms import LoanForm, MemberForm
from datetime import date
from django.core.paginator import Paginator

from django.contrib.admin.views.decorators import staff_member_required
from reportlab.pdfgen import canvas
from django.utils.timezone import now

import random
# ---------- Home ----------
def home(request):
    return render(request, 'loan/home.html')


# ---------- Member CRUD ----------
def member_list(request):
    members = Member.objects.all()
    paginator = Paginator(members, 1) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'loan/member_list.html', {'members': members ,'page_obj': page_obj})

def generate_unique_member_id():
    while True:
        random_id = str(random.randint(0, 999999)).zfill(6)  
        if not Member.objects.filter(member_id=random_id).exists():
            return random_id
def member_create(request):
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            member = form.save(commit=False)
            if not member.member_id:
                member.member_id = generate_unique_member_id()
            member.save()
            return redirect('member_list') 
    else:
        form = MemberForm()
    return render(request, 'loan/member_form.html', {'form': form})

def member_update(request, pk):
    member = get_object_or_404(Member, pk=pk)
    form = MemberForm(request.POST or None, instance=member)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('member_list')
    return render(request, 'loan/member_form.html', {'form': form})

def member_delete(request, pk):
    member = get_object_or_404(Member, pk=pk)
    if request.method == 'POST':
        member.delete()
        return redirect('member_list')
    return render(request, 'loan/member_confirm_delete.html', {'member': member})


# ---------- Loan CRUD ----------
def loan_list(request):
    loans = Loan.objects.all()
    paginator = Paginator(loans, 1) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'loan/loan_list.html', {'loans': loans ,'page_obj': page_obj})

def loan_create(request):
    form = LoanForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        loan=form.save()
        generate_loan_schedule(loan)
        return redirect('loan_list')
    return render(request, 'loan/loan_form.html', {'form': form})

def loan_update(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    form = LoanForm(request.POST or None, instance=loan)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('loan_list')
    return render(request, 'loan/loan_form.html', {'form': form})

def loan_delete(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    if request.method == 'POST':
        loan.delete()
        return redirect('loan_list')
    return render(request, 'loan/loan_confirm_delete.html', {'loan': loan})


# ---------- Interest Calculation ----------
def generate_loan_schedule(loan):
    months = loan.loan_term_months
    current_date = loan.start_date
    balance = loan.principal_amount

    for i in range(months):
        if loan.interest_method == 'Reducing':
            monthly_interest = (balance * loan.interest_rate / 100) / 12
            principal_component = loan.principal_amount / months
            balance = max(balance - principal_component, 0)
        elif loan.interest_method == 'Flat':
            monthly_interest = (loan.principal_amount * loan.interest_rate / 100) / 12
            principal_component = loan.principal_amount / months
        elif loan.interest_method == 'Balloon':
            if i == months - 1:
                monthly_interest = (loan.principal_amount * loan.interest_rate / 100) * (months / 12)
                principal_component = 0
            else:
                monthly_interest = 0
                principal_component = 0

        LoanInterest.objects.create(
            loan=loan,
            month=current_date,
            interest_amount=round(monthly_interest, 2),
            principal_component=round(principal_component, 2),
            interest_rate=loan.interest_rate,
            method=loan.interest_method,
        )

       
        month = current_date.month + 1 if current_date.month < 12 else 1
        year = current_date.year if current_date.month < 12 else current_date.year + 1
        day = min(current_date.day, 28)  
        current_date = date(year, month, day)

# ---------- Interest List with Filter ----------

def interest_list(request):
    interests = LoanInterest.objects.all().order_by('-month')

    member_id = request.GET.get('member')
    if member_id:
        interests = interests.filter(loan__member__id=member_id)

    method = request.GET.get('method')
    if method:
        interests = interests.filter(method=method)

    month = request.GET.get('month')
    year = request.GET.get('year')
    if month and year:
        interests = interests.filter(month__month=month, month__year=year)

    paginator = Paginator(interests, 5)  
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    members = Member.objects.all()
    context = {
        'page_obj': page_obj,
        'members': members,
        'interests': interests
    }
    return render(request, 'loan/interest_list.html', context)


def loan_schedule(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    schedule = LoanInterest.objects.filter(loan=loan).order_by('month')
    
    context = {
        'loan': loan,
        'schedule': schedule,
    }
    return render(request, 'loan/loan_schedule.html', context)