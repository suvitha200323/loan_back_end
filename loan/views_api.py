from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from datetime import date
from .models import Member, Loan, LoanInterest
from .serializers import MemberSerializer, LoanSerializer, LoanInterestSerializer
import random
from dateutil.relativedelta import relativedelta 
import openpyxl
from rest_framework.decorators import api_view
from django.http import HttpResponse
from decimal import Decimal, getcontext



class MemberAPIView(APIView):

    def get(self, request, pk=None):
        if pk:
            try:
                obj = Member.objects.get(pk=pk)
            except Member.DoesNotExist:
                return Response({"error": "Member not found"}, status=status.HTTP_404_NOT_FOUND)
            serializer = MemberSerializer(obj)
            return Response(serializer.data) 
        else:
            queryset = Member.objects.all()
            serializer = MemberSerializer(queryset, many=True)
            return Response(serializer.data)

    def generate_unique_member_id(self):  
        while True:
          random_id = str(random.randint(0, 999999)).zfill(6)
          if not Member.objects.filter(member_id=random_id).exists():
            return random_id

    def post(self, request):
       serializer = MemberSerializer(data=request.data)
       if serializer.is_valid():
           validated_data = serializer.validated_data

        
           if not validated_data.get('member_id'):
             validated_data['member_id'] = self.generate_unique_member_id()

        
           member = serializer.save(**validated_data)

           return Response(MemberSerializer(member).data, status=status.HTTP_201_CREATED)

       return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request, pk):
        try:
            obj = Member.objects.get(pk=pk)
        except Member.DoesNotExist:
            return Response({"error": "Member not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = MemberSerializer(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            obj = Member.objects.get(pk=pk)
        except Member.DoesNotExist:
            return Response({"error": "Member not found"}, status=status.HTTP_404_NOT_FOUND)
        obj.delete()
        return Response({"message": "Deleted successfully"}, status=status.HTTP_204_NO_CONTENT)
#-------------------------------------------loan-----------------------------------

class LoanAPIView(APIView):
    def get(self, request, pk=None):
        if pk:
            try:
                obj = Loan.objects.get(pk=pk)
            except Loan.DoesNotExist:
                return Response({"error": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)
            serializer = LoanSerializer(obj)
            return Response(serializer.data)
        else:
            queryset = Loan.objects.all()
            serializer = LoanSerializer(queryset, many=True)
            return Response(serializer.data)
        
    def generate_unique_loan_id(self):
       while True:
         random_id = str(random.randint(0, 999999)).zfill(6)
         if not Loan.objects.filter(loan_id=random_id).exists():
            return random_id

    def post(self, request):
        data = request.data.copy()
    
        data['member'] = data.get('member')['id']
        serializer = LoanSerializer(data=data)
        print("serializer.is_valid()", serializer.is_valid())

        if serializer.is_valid():
            validated_data = serializer.validated_data

        
            if not validated_data.get('loan_id'):
               validated_data['loan_id'] = self.generate_unique_loan_id()

        
            loan = serializer.save(**validated_data)

      
            generate_loan_schedule(loan)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
          print(serializer.errors)
          return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk):
        try:
           obj = Loan.objects.get(pk=pk)
        except Loan.DoesNotExist:
           return Response({"error": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['member'] = data.get('member')['id']

        serializer = LoanSerializer(obj, data=data)
        if serializer.is_valid():
             validated_data = serializer.validated_data

             if not validated_data.get('loan_id'):
                 validated_data['loan_id'] = self.generate_unique_loan_id()

             try:
            
                loan = serializer.save(**validated_data)

           
                deleted_count, _ = LoanInterest.objects.filter(loan=loan).delete()
                print(f"🧾 Deleted {deleted_count} old schedule entries for Loan ID {loan.loan_id}")

           
                generate_loan_schedule(loan)
                print(f"✅ New schedule generated successfully for Loan ID {loan.loan_id}")

                return Response(serializer.data, status=status.HTTP_200_OK)

             except Exception as e:
                 print("❌ Error in schedule regeneration:", e)
                 return Response(
                {"error": "Failed to regenerate schedule", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
               )
  
        else:
               return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

   
        return Response({"error": "Unexpected error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    
    def delete(self, request, pk):
        try:
            obj = Loan.objects.get(pk=pk)
        except Loan.DoesNotExist:
            return Response({"error": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)
        obj.delete()
        return Response({"message": "Deleted successfully"}, status=status.HTTP_204_NO_CONTENT)
    
class LoanScheduleAPIView(APIView):
    def get(self, request, pk):
        try:
            loan = Loan.objects.get(pk=pk)
        except Loan.DoesNotExist:
            return Response({"error": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)
        
        schedule = LoanInterest.objects.filter(loan=loan).order_by('month')
        serializer = LoanInterestSerializer(schedule, many=True)
        return Response(serializer.data)
         
       
#------------------------interest calculation----------------------------------

class LoanInterestAPIView(APIView):
    def get(self, request, pk=None):
        if pk:
            try:
                obj = LoanInterest.objects.get(pk=pk)
            except LoanInterest.DoesNotExist:
                return Response({"error": "Interest record not found"}, status=status.HTTP_404_NOT_FOUND)
            serializer = LoanInterestSerializer(obj)
            return Response(serializer.data)
        else:
            queryset = LoanInterest.objects.all().order_by('-month')
            serializer = LoanInterestSerializer(queryset, many=True)
            return Response(serializer.data)



#-------------------------------------------------------------------------------------------------





# getcontext().prec = 10

# def generate_loan_schedule(loan):
#     print(f"Generating schedule for Loan ID: {loan.loan_id}")
#     months = loan.loan_term_months
#     current_date = loan.start_date
#     balance = Decimal(loan.principal_amount)
#     r = Decimal(loan.interest_rate) / 100 / 12  

#     for i in range(months):
#         if loan.interest_method == 'Reducing':
#             monthly_interest = (balance * r)
#             principal_component = loan.principal_amount / months
#             balance = max(balance - principal_component, 0)

#         elif loan.interest_method == 'Flat':
#             monthly_interest = (loan.principal_amount * r)
#             principal_component = loan.principal_amount / months

#         elif loan.interest_method == 'Balloon':
#                if i == months - 1:
#                    monthly_interest = (
#                   loan.principal_amount
#                  * loan.interest_rate
#                  * Decimal(months) / Decimal('1200') 
#                  )
#                    principal_component = loan.principal_amount
#                else:
#                   monthly_interest = Decimal('0.00')
#                   principal_component = Decimal('0.00')

#         elif loan.interest_method == 'Constant':  
#             if r > 0:
#                 emi = loan.principal_amount * (r * (1 + r) ** months) / ((1 + r) ** months - 1)
#             else:
#                 emi = loan.principal_amount / months

#             monthly_interest = balance * r
#             principal_component = emi - monthly_interest
#             balance = max(balance - principal_component, 0)


#         elif loan.interest_method == 'Simple':
#             total_interest = (loan.principal_amount * loan.interest_rate * Decimal(months) / Decimal(12)) / Decimal(100)
#             monthly_interest = total_interest / Decimal(months)
#             principal_component = loan.principal_amount / Decimal(months)
#             balance = max(balance - principal_component, 0)
    

#         elif loan.interest_method == 'Compound':
           
#             monthly_interest = (balance * r)
#             balance = balance + monthly_interest  
#             principal_component = Decimal('0.00')
              
        
#         LoanInterest.objects.create(
#             loan=loan,
#             month=current_date,
#             interest_amount=round(monthly_interest, 2),
#             principal_component=round(principal_component, 2),
#             interest_rate=loan.interest_rate,
#             method=loan.interest_method,
#         )

#         current_date += relativedelta(months=1)

#     loan.balance = round(balance, 2)
#     loan.save()


from decimal import Decimal, getcontext
from dateutil.relativedelta import relativedelta
from .models import LoanInterest

getcontext().prec = 10

def generate_loan_schedule(loan):
    print(f"Generating schedule for Loan ID: {loan.loan_id}")
    months = loan.loan_term_months
    current_date = loan.start_date
    balance = Decimal(loan.principal_amount)
    r = Decimal(loan.interest_rate) / 100 / 12  

    for i in range(months):
        monthly_interest = Decimal('0.00')
        principal_component = Decimal('0.00')
        monthly_due = Decimal('0.00')

        if loan.interest_method == 'Reducing':
            monthly_interest = balance * r
            principal_component = loan.principal_amount / months
            monthly_due = principal_component + monthly_interest
            balance = max(balance - principal_component, 0)

        elif loan.interest_method == 'Flat':
            monthly_interest = loan.principal_amount * r
            principal_component = loan.principal_amount / months
            monthly_due = principal_component + monthly_interest

        elif loan.interest_method == 'Balloon':
            if i == months - 1:
                monthly_interest = (
                    loan.principal_amount
                    * loan.interest_rate
                    * Decimal(months)
                    / Decimal('1200')
                )
                principal_component = loan.principal_amount
                monthly_due = principal_component + monthly_interest
            else:
                monthly_interest = Decimal('0.00')
                principal_component = Decimal('0.00')
                monthly_due = Decimal('0.00')

        elif loan.interest_method == 'Constant':  
            if r > 0:
                emi = loan.principal_amount * (r * (1 + r) ** months) / ((1 + r) ** months - 1)
            else:
                emi = loan.principal_amount / months

            monthly_interest = balance * r
            principal_component = emi - monthly_interest
            balance = max(balance - principal_component, 0)
            monthly_due = emi

        elif loan.interest_method == 'Simple':
            total_interest = (
                (loan.principal_amount * loan.interest_rate * Decimal(months) / Decimal(12)) 
                / Decimal(100)
            )
            monthly_interest = total_interest / Decimal(months)
            principal_component = loan.principal_amount / Decimal(months)
            monthly_due = principal_component + monthly_interest
            balance = max(balance - principal_component, 0)

        elif loan.interest_method == 'Compound':
            monthly_interest = balance * r
            balance = balance + monthly_interest  
            principal_component = Decimal('0.00')
            monthly_due = monthly_interest  

        
        LoanInterest.objects.create(
            loan=loan,
            month=current_date,
            interest_amount=round(monthly_interest, 2),
            principal_component=round(principal_component, 2),
            monthly_due=round(monthly_due, 2),
            interest_rate=loan.interest_rate,
            method=loan.interest_method,
        )

        current_date += relativedelta(months=1)

    loan.balance = round(balance, 2)
    loan.save()

#------------------------loan interset--------------------------------------------------------

@api_view(['GET'])
def loan_schedule_api(request, pk):
    try:
        schedules = LoanInterest.objects.filter(loan_id=pk).order_by('month')
        serializer = LoanInterestSerializer(schedules, many=True)
        return Response(serializer.data)
    except LoanInterest.DoesNotExist:
        return Response({"error": "No schedule found"}, status=404)
#--------------------ghvdgxd