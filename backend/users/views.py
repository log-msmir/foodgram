from django import http
from django.contrib.auth import get_user_model
from django.db.models import Count, Exists, F, Prefetch, Sum
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.utils.encoding import escape_uri_path
from rest_framework import viewsets, mixins, status, serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.serializers import ValidationError
from rest_framework.views import APIView
import weasyprint

from .models import Subscription, Favourite, ShoppingCart
from food.models import Recipe, Ingredient
from .serializers import (
    UserSerializer, UserAvatarSerializer, PasswordChangeSerializer,
    UserRegistrationSerializer, UserSubscriptionSerializer,
)
from food.serializers import RecipeCompactSerializer
from core.pagination import PageNumberPaginationWithLimit

User = get_user_model()


class UserViewSet(
    mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Вьюсет для работы с пользователями."""

    queryset = User.objects.all()
    http_method_names = ('get', 'post', 'put', 'delete')
    pagination_class = PageNumberPaginationWithLimit

    def get_serializer_class(self):
        if self.action == 'me_avatar':
            return UserAvatarSerializer
        elif self.action == 'set_password':
            return PasswordChangeSerializer
        elif self.action == 'create':
            return UserRegistrationSerializer
        return UserSerializer

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsAuthenticated],
    )
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(
            detail=False,
            methods=['put'],
            url_path='me/avatar',
            permission_classes=[IsAuthenticated]
    )
    def me_avatar(self, request):
        serializer = self.get_serializer(request.user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    @me_avatar.mapping.delete
    def me_avatar_delete(self, request):
        user = request.user
        user.avatar = ''
        user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
            detail=False,
            methods=['post'],
            permission_classes=[IsAuthenticated]
    )
    def set_password(self, request):
        serializer = self.get_serializer(
            request.user, data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserSubscribeAPIView(APIView):
    """Вьюсет для работы с подписками."""

    permission_classes = (IsAuthenticated,)
    http_method_names = ('get', 'post', 'delete')
    pagination_class = PageNumberPaginationWithLimit

    def get_following_user(self):
        return get_object_or_404(User, id=self.kwargs['id'])

    def get_queryset(self):
        queryset = (
            User.objects.filter(following__follower=self.request.user)
            .annotate(
                is_subscribed=Exists(
                    Subscription.objects.filter(
                        follower=self.request.user, following=F('following')
                    )),
                recipes_count=Count('recipes'))
            .prefetch_related(
                Prefetch(
                    'recipes',
                    queryset=Recipe.objects.only(
                        'id', 'name', 'image', 'cooking_time'
                    ))
            )
        )
        if self.kwargs.get('id') is not None:
            return queryset.get(following__following=self.get_following_user())
        return queryset

    def get(self, request):
        queryset = self.get_queryset()
        paginator = self.pagination_class()
        paginated_queryset = paginator.paginate_queryset(queryset, request)
        serializer = UserSubscriptionSerializer(
            paginated_queryset, many=True, context={'request': request})
        return paginator.get_paginated_response(serializer.data)

    def post(self, request, id):
        follower, following = request.user, self.get_following_user()
        if follower == following:
            raise ValidationError('Вы не можете подписываться на самого себя')
        if (
            Subscription.objects.filter(follower=follower, following=following)
            .exists()
        ):
            raise ValidationError(f'Вы уже подписаны на: {following}')

        Subscription.objects.create(
            follower=follower, following=following
        )
        serializer = UserSubscriptionSerializer(
            self.get_queryset(), context={'request': request}
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request, id):
        try:
            subscription = (
                Subscription.objects.get(
                    follower=request.user, following=self.get_following_user()
                )
            )
            subscription.delete()
        except Subscription.DoesNotExist:
            raise serializers.ValidationError(
                'Подписки не существует'
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserFavouriteAPIView(APIView):
    """Вьюсет для работы с избранным."""

    permission_classes = (IsAuthenticated,)
    http_method_names = ('post', 'delete')

    def get_recipe(self):
        return get_object_or_404(Recipe, pk=self.kwargs['id'])

    def post(self, request, id):
        favorite_recipe, created = Favourite.objects.get_or_create(
            user=request.user, recipe=self.get_recipe()
        )
        if not created:
            raise serializers.ValidationError(
                f'Рецепт: {id} - ранее был добавлен в избранное'
            )
        return Response(
            RecipeCompactSerializer(
                favorite_recipe.recipe, context={'request': request}
            ).data,
            status=status.HTTP_201_CREATED)

    def delete(self, request, id):
        try:
            favorite_recipe = (
                Favourite.objects.get(
                    user=request.user, recipe=self.get_recipe()
                )
            )
            favorite_recipe.delete()
        except Favourite.DoesNotExist:
            raise serializers.ValidationError(
                'Рецепта нет в избранном'
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class ShoppingCartAPIView(APIView):
    """Вьюсет для работы с корзиной покупок."""

    permission_classes = (IsAuthenticated,)
    http_method_names = ('get', 'post', 'delete')

    def get_recipe(self):
        return get_object_or_404(Recipe, pk=self.kwargs['id'])

    def get(self, request):
        cart = (
            Ingredient.objects.filter(
                recipes__recipe__shopping_cart__user=request.user)
                .annotate(
                    amount=Sum(F('recipes__amount'))
                ).order_by('-amount')
        )
        html = render_to_string(
            'shopping_cart/cart_template.html', {'cart': cart}
        )
        response = http.HttpResponse(content_type='application/pdf')
        filename = f'filename=Shopping_cart_{request.user.username}.pdf'
        response['Content-Disposition'] = (
            f'attachment; filename="{escape_uri_path(filename)}"')
        weasyprint.HTML(string=html).write_pdf(response)
        return response

    def post(self, request, id):
        cart, created = ShoppingCart.objects.get_or_create(
            user=request.user, recipe=self.get_recipe()
        )
        if not created:
            raise serializers.ValidationError(
                f'Рецепт: {id} - ранее был добавлен в корзину'
            )
        return Response(
            RecipeCompactSerializer(
                cart.recipe, context={'request': request}
            ).data,
            status=status.HTTP_201_CREATED
        )

    def delete(self, request, id):
        try:
            recipe_in_cart = ShoppingCart.objects.get(
                user=self.request.user, recipe=self.get_recipe()
            )
            recipe_in_cart.delete()
        except ShoppingCart.DoesNotExist:
            raise serializers.ValidationError(
                'Рецепта нет в корзине'
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
