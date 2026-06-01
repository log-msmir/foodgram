from django.contrib import admin

from .models import RecipeTag, RecipeIngredient, Recipe, Tag, Ingredient


class TagInLine(admin.TabularInline):
    model = RecipeTag


class IngredientInLine(admin.TabularInline):
    model = RecipeIngredient


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'cooking_time', 'created_at')
    list_display_links = ('name',)
    list_filter = ('author', 'cooking_time')
    readonly_fields = ('author', 'short_link')
    search_fields = ('name',)
    inlines = (TagInLine, IngredientInLine)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug')
    list_display_links = ('name',)
    list_editable = ('slug',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'slug')


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'measurement_unit')
    list_display_links = ('name',)
    list_editable = ('measurement_unit',)
    list_filter = ('measurement_unit',)
    search_fields = ('name',)
