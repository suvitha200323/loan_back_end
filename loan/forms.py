from django import forms
from .models import Member, Loan, LoanInterest

class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['first_name','last_name','email','phone_number','is_active']


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = '__all__'
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class LoanInterestForm(forms.ModelForm):
    class Meta:
        model = LoanInterest
        fields = ['loan', 'month', 'interest_amount', 'principal_component', 'interest_rate', 'method']
        widgets = {
            'month': forms.DateInput(attrs={'type': 'date'}),
        }
