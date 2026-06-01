from django.db.models import Exists, OuterRef, Prefetch, Value
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
import shortuuid


from .models import Ingredient, Recipe, RecipeIngredient, RecipeTag, Tag
from users.models import Favourite, ShoppingCart
from .viewsets import ListRetrieveViewSet
from .serializers import (
    IngredientSerializer, RecipeDetailSerializer, RecipeWriteSerializer,
    TagSerializer
)
from .filters import IngredientFilter, RecipeFilter
from core.pagination import PageNumberPaginationWithLimit
from core.permissions import IsOwnerOrReadOnlyAndAuthenticated


class TagViewSet(ListRetrieveViewSet):
    """Вьюсет для работы с тегами."""

    http_method_names = ('get',)
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class IngredientViewSet(ListRetrieveViewSet):
    """Вьюсет для работы с ингредиентами."""

    http_method_names = ('get',)
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = IngredientFilter


class RecipeViewSet(viewsets.ModelViewSet):
    """Вьюсет для работы с рецептами."""

    http_method_names = ('get', 'post', 'patch', 'delete')
    pagination_class = PageNumberPaginationWithLimit
    permission_classes = (IsOwnerOrReadOnlyAndAuthenticated,)
    filter_backends = (DjangoFilterBackend,)
    filterset_class = RecipeFilter

    def get_serializer_class(self):
        if self.action in ('create', 'partial_update'):
            return RecipeWriteSerializer
        return RecipeDetailSerializer

    def get_queryset(self):
        if self.request.user.is_authenticated:
            is_in_shopping_cart = Exists(
                ShoppingCart.objects.filter(
                    user=self.request.user, recipe=OuterRef('pk')
                ))
            is_favorited = Exists(
                Favourite.objects.filter(
                    user=self.request.user, recipe=OuterRef('pk')
                ))
        else:
            is_in_shopping_cart = Value(False)
            is_favorited = Value(False)

        return (
            Recipe.objects.annotate(
                is_in_shopping_cart=is_in_shopping_cart,
                is_favorited=is_favorited)
                .select_related('author')
                .prefetch_related(
                    Prefetch(
                        'tags',
                        queryset=RecipeTag.objects.select_related('tag')
                    ),
                    Prefetch(
                        'ingredients',
                        queryset=(
                            RecipeIngredient.objects.select_related(
                                'ingredient'
                            )
                        )
                    )
                )
                .order_by('-created_at')
        )

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=['get'], url_path='get-link')
    def get_link(self, request, pk):
        recipe = get_object_or_404(Recipe, pk=pk)
        if not recipe.short_link:
            recipe.short_link = shortuuid.uuid()
            recipe.save()
        return Response(
            {'short-link': request.build_absolute_uri(
                f'/s/{recipe.short_link}')},
            status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class RecipeShortLinkView(View):
    """Представление для перенаправления по коротким ссылкам."""

    http_method_names = ('get',)

    def get(self, request, short_path):
        recipe = get_object_or_404(Recipe, short_link=short_path)
        return HttpResponse(
            '<meta http-equiv="refresh"'
            f'content="0;url=/recipes/{recipe.id}/">',
            status=200
        )
