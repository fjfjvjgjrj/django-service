from django.contrib import admin
from .models import  Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'status', 'priority', 'created_at')
    list_filter = ('status', 'priority')
    search_fields = ('title', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'author')

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author_id = request.user.id
        super().save_model(request, obj, form, change)


