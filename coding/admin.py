from django.contrib import admin
from .models import CodingQuestion, TestCase, CodeSubmission

admin.site.register(CodingQuestion)
admin.site.register(TestCase)
admin.site.register(CodeSubmission)
