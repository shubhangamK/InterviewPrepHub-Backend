from rest_framework import serializers
from .models import Company, CompanyQuestion, CompanyReview

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'name']

class CompanyQuestionSerializer(serializers.ModelSerializer):
    companies = CompanySerializer(many=True, read_only=True)
    level = serializers.CharField()
    date_of_creation = serializers.DateTimeField(read_only=True)

    class Meta:
        model = CompanyQuestion
        fields = [
            'id', 'companies', 'level', 'question', 'answer',
            'date_of_creation', 'description', 'role',
            'min_experience', 'max_experience',
        ]

class CompanyReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyReview
        fields = '__all__'
