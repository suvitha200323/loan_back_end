from rest_framework import serializers
from .models import Member, Loan, LoanInterest

class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Member
        fields = '__all__'

class LoanSerializer(serializers.ModelSerializer):
    member_display = serializers.SerializerMethodField()

    class Meta:
        model = Loan
        fields = '__all__'
        
    def get_member_display(self, obj):
       
        if obj.member:
            return f"{obj.member.member_id} - {obj.member.first_name} {obj.member.last_name}"
        return None
    
class LoanInterestSerializer(serializers.ModelSerializer):
    loan = LoanSerializer()
    month = serializers.DateField(format="%Y-%m-%d", required=False, allow_null=True)
    class Meta:
        model = LoanInterest
        fields = '__all__'
