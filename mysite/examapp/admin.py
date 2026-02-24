from django.contrib import admin
from .models import Profile, Course, Question, Result

admin.site.register(Profile)
admin.site.register(Course)
admin.site.register(Question)
admin.site.register(Result)