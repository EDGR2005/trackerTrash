from django.contrib import admin
from modules.access.public import RoleScopedAdmin

from .models import ContentCategory, ContentTip, DropOffPoint


@admin.register(ContentCategory)
class ContentCategoryAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("name", "color", "sort_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ContentTip)
class ContentTipAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("title", "topic", "is_active")
    list_filter = ("topic", "is_active")
    search_fields = ("title", "body")


@admin.register(DropOffPoint)
class DropOffPointAdmin(RoleScopedAdmin, admin.ModelAdmin):
    list_display = ("name", "address", "accepts", "is_active")
    search_fields = ("name", "address")
