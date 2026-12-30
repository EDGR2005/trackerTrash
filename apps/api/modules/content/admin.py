from django.contrib import admin

from .models import ContentCategory, ContentTip, DropOffPoint


@admin.register(ContentCategory)
class ContentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "color", "sort_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ContentTip)
class ContentTipAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "is_active")
    list_filter = ("topic", "is_active")
    search_fields = ("title", "body")


@admin.register(DropOffPoint)
class DropOffPointAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "accepts", "is_active")
    search_fields = ("name", "address")
