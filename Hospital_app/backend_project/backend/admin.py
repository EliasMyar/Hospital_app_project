from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, AuthToken, Patients

@admin.register(Patients)
class PatientsAdmin(admin.ModelAdmin):
    search_fields = ('first', 'last', 'id')
    list_display = ('first', 'last', 'birthdate')
    # read-only: the admin can look patients up but never edit or delete them
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    autocomplete_fields = ('patient',)

class CustomUserAdmin(UserAdmin):
    inlines = [UserProfileInline]

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
admin.site.register(AuthToken)

   