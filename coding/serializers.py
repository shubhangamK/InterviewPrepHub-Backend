from rest_framework import serializers
from .models import CodingQuestion, TestCase, CodeSubmission

class TestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = ['id', 'input_data', 'expected_output', 'is_hidden', 'order_index', 'explanation']

class CodingQuestionListSerializer(serializers.ModelSerializer):
    difficulty = serializers.CharField(source='get_difficulty_display')
    companies = serializers.SerializerMethodField()

    class Meta:
        model = CodingQuestion
        fields = ['id', 'title', 'difficulty', 'companies', 'date_of_creation']

    def get_companies(self, obj):
        return list(obj.companies.values_list('name', flat=True))

class CodingQuestionDetailSerializer(serializers.ModelSerializer):
    difficulty = serializers.CharField(source='get_difficulty_display')
    test_cases = TestCaseSerializer(many=True, read_only=True)

    class Meta:
        model = CodingQuestion
        fields = [
            'id', 'title', 'description', 'difficulty',
            'starter_code_java', 'starter_code_python',
            'starter_code_cpp', 'starter_code_javascript',
            'test_cases', 'date_of_creation',
        ]

class CreateCodingQuestionSerializer(serializers.Serializer):
    title = serializers.CharField()
    description = serializers.CharField()
    difficulty = serializers.CharField()
    company_ids = serializers.ListField(child=serializers.IntegerField(), required=False)
    starter_code_java = serializers.CharField(allow_blank=True, required=False)
    starter_code_python = serializers.CharField(allow_blank=True, required=False)
    starter_code_cpp = serializers.CharField(allow_blank=True, required=False)
    starter_code_javascript = serializers.CharField(allow_blank=True, required=False)
    test_cases = serializers.ListField(required=False)

class SubmitCodeSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    language = serializers.CharField()
    code = serializers.CharField()

class CodeSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodeSubmission
        fields = '__all__'
