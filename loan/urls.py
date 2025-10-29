# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Member CRUD
    path('members/', views.member_list, name='member_list'),
    path('members/add/', views.member_create, name='member_create'),
    path('members/<int:pk>/edit/', views.member_update, name='member_update'),
    path('members/<int:pk>/delete/', views.member_delete, name='member_delete'),

    # Loan CRUD
    path('loans/', views.loan_list, name='loan_list'),
    path('loans/add/', views.loan_create, name='loan_create'),
    path('loans/<int:pk>/edit/', views.loan_update, name='loan_update'),
    path('loans/<int:pk>/delete/', views.loan_delete, name='loan_delete'),

    # Interest
    path('interests/', views.interest_list, name='interest_list'),
    
]
