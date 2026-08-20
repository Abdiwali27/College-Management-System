from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    search_fields = ("name","email")
    list_display = ("id","name","email","age")

    

    # ordering = ("name",)

    