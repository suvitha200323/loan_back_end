from django.db import models

class Member(models.Model):
    member_id = models.CharField(max_length=20, unique=True,blank=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone_number = models.CharField(max_length=15)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Loan(models.Model):
    INTEREST_METHODS = (
        ('Reducing', 'Reducing Balance(12)'),
        ('Flat', 'Flat Rate(10)'),
        ('Balloon', 'Balloon Payment(11)'),
        ('Constant', 'Constant Repayment (EMI)(10.5)'),   
        ('Simple', 'Simple Interest(9)'),               
        ('Compound', 'Compound Interest(8)'),           
    )

    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    loan_id = models.CharField(max_length=20, unique=True, blank=True)
    principal_amount = models.DecimalField(max_digits=12, decimal_places=2)
    balance = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    interest_method = models.CharField(max_length=15, choices=INTEREST_METHODS)
    loan_term_months = models.PositiveIntegerField()
    start_date = models.DateField()
    end_date = models.DateField(blank=True,null=True)
    status = models.CharField(max_length=10, choices=(('Active','Active'),('Closed','Closed')), default='Active')
    class Meta:
        indexes = [
            models.Index(fields=['loan_id', 'member']),
        ]

    def __str__(self):
        return f"{self.loan_id} - {self.member}"


class LoanInterest(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    month = models.DateField()
    interest_amount = models.DecimalField(max_digits=12, decimal_places=2)
    principal_component = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    method = models.CharField(max_length=10)
    monthly_due = models.DecimalField(max_digits=12, decimal_places=2)
    
    class Meta:
        indexes = [
            models.Index(fields=['loan', 'month']),
        ]

    def __str__(self):
        return f"{self.loan} - {self.month}"
