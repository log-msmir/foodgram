from django.contrib.auth import get_user_model
import django_filters
from django_filters import rest_framework

from food.models import Ingredient, Recipe, Tag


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
    tags = django_filters.AllValuesMultipleFilter(
        field_name='tags__tag__slug', conjoined=True
    )

    class Meta:
        model = Recipe
        fields = ('author', 'is_favorited', 'is_in_shopping_cart', 'tags')

