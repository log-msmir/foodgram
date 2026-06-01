from django.contrib.auth import get_user_model
import django_filters
from django_filters import rest_framework


from .models import Ingredient, Recipe, Tag, RecipeTag

User = get_user_model()


class IngredientFilter(rest_framework.FilterSet):
    """Кастомный фильтр для ингредиентов."""

    name = django_filters.CharFilter(method='name_filter')

    class Meta:
        model = Ingredient
        fields = ('name',)

    def name_filter(self, queryset, name, value):
        if value:
            queryset = (
                queryset.filter(name__istartswith=value).order_by('name')
            )
        return queryset


class RecipeFilter(rest_framework.FilterSet):
    """Кастомный фильтр для рецептов."""

    author = django_filters.ModelChoiceFilter(queryset=User.objects.all())
    is_favorited = django_filters.NumberFilter(lookup_expr='exact')
    is_in_shopping_cart = django_filters.NumberFilter(lookup_expr='exact')
    tags = django_filters.ModelMultipleChoiceFilter(
        queryset=Tag.objects.all(),
        method='filter_tags',
        to_field_name='slug',
    )

    class Meta:
        model = Recipe
        fields = ('author', 'is_favorited', 'is_in_shopping_cart', 'tags')

    def filter_tags(self, queryset, name, value):
        if value:
            recipe_ids = (
                RecipeTag.objects.filter(
                    tag__in=value
                    ).values_list('recipe_id', flat=True)
            )
            return queryset.filter(id__in=recipe_ids)
        return queryset
