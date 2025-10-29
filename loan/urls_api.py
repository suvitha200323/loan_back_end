
from django.urls import path
from loan import views_api as views

urlpatterns = [
    # Member URLs
    path('member/', views.MemberAPIView.as_view(), name='api_member'),
    path('member/<int:pk>/', views.MemberAPIView.as_view(), name='api_member_detail'),
    path('member/create/', views.MemberAPIView.as_view(), name='api_member_create'),
    path('member/update/<int:pk>/', views.MemberAPIView.as_view(), name='api_member_update'),
    path('member/delete/<int:pk>/', views.MemberAPIView.as_view(), name='api_member_delete'),

    # Loan URLs
    path('loan/', views.LoanAPIView.as_view(), name='api_loan'),
    path('loan/<int:pk>/', views.LoanAPIView.as_view(), name='api_loan_detail'),
    path('loan/create/', views.LoanAPIView.as_view(), name='api_loan_create'),
    path('loan/update/<int:pk>/', views.LoanAPIView.as_view(), name='api_loan_update'),
    path('loan/delete/<int:pk>/', views.LoanAPIView.as_view(), name='api_loan_delete'),
    path('loan/<int:pk>/schedule/',views.LoanScheduleAPIView.as_view(),name='api_loan_shedule'),
    # Loan Interest URLs
    path('loaninterest/', views.LoanInterestAPIView.as_view(), name='api_loaninterest'),
    path('loaninterest/<int:pk>/', views.LoanInterestAPIView.as_view(), name='api_loaninterest_detail'),
  

    ]
