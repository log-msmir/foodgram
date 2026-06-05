from django import http
from django.contrib.auth import get_user_model
from django.db.models import Exists, F, Prefetch, Sum
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.utils.encoding import escape_uri_path
from djoser.views import UserViewSet as DjoserUserViewSet
from rest_framework import status, serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
import weasyprint

from users.models import Subscription, Favourite, ShoppingCart
from food.models import Recipe, Ingredient
from .serializers import (
    UserSubscriptionSerializer, SubscriptionSerializer, FavoriteSerializer,
    ShoppingCartSerializer, UserAvatarSerializer
)
from api.pagination import PageNumberPaginationWithLimit

User = get_user_model()


class UserViewSet(DjoserUserViewSet):
    """Вьюсет для работы с пользователями."""

    queryset = User.objects.all()
    http_method_names = ('get', 'post', 'put', 'delete')
    pagination_class = PageNumberPaginationWithLimit

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsAuthenticated],
    )
    def me(self, request, *args, **kwargs):
        return super().me(request, *args, **kwargs)

    @action(
        detail=False,
        methods=['put'],
        url_path='me/avatar',
        permission_classes=[IsAuthenticated]
    )
    def me_avatar(self, request):
        serializer = UserAvatarSerializer(request.user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    @me_avatar.mapping.delete
    def me_avatar_delete(self, request):
        user = request.user
        user.avatar = ''
        user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserSubscribeAPIView(APIView):
    """Вьюсет для работы с подписками."""

    permission_classes = (IsAuthenticated,)
    http_method_names = ('get', 'post', 'delete')
    pagination_class = PageNumberPaginationWithLimit

    def get_object(self):
        return get_object_or_404(User, id=self.kwargs['id'])

    def get_queryset(self):
        queryset = (
            User.objects.filter(following__follower=self.request.user)
            .annotate(
                is_subscribed=Exists(
                    Subscription.objects.filter(
                        follower=self.request.user, following=F('following')
                    )),
            )
            .prefetch_related(
                Prefetch(
                    'recipes',
                    queryset=Recipe.objects.only(
                        'id', 'name', 'image', 'cooking_time'
                    ))
            )
        )
        if self.kwargs.get('id') is not None:
            return queryset.get(following__following=self.get_object())
        return queryset

    def get(self, request):
        queryset = self.get_queryset()
        paginator = self.pagination_class()
        paginated_queryset = paginator.paginate_queryset(queryset, request)
        serializer = UserSubscriptionSerializer(
            paginated_queryset, many=True, context={'request': request})
        return paginator.get_paginated_response(serializer.data)

    def post(self, request, id):
        serializer = SubscriptionSerializer(
            data={
                'follower': request.user.pk,
                'following': self.get_object().pk
            },
            context={
                'request': request
            }
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request, id):
        deleted, _ = Subscription.objects.filter(
            follower=request.user, following=self.get_object()
        ).delete()
        if not deleted:
            raise serializers.ValidationError('Подписки не существует')
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserFavouriteAPIView(APIView):
    """Вьюсет для работы с избранным."""

    permission_classes = (IsAuthenticated,)
    http_method_names = ('post', 'delete')

    def get_object(self):
        return get_object_or_404(Recipe, pk=self.kwargs['id'])

    def post(self, request, id):
        serializer = FavoriteSerializer(
            data={'user': request.user.pk, 'recipe': self.get_object().pk},
            context={'request': request}
        )
        # Передается для формирования полных url изображений по ТЗ.
        # могу изменить на метод филды, но это выглядит более корректным
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request, id):
        deleted, _ = Favourite.objects.filter(
            user=request.user, recipe=self.get_object()
        ).delete()
        if not deleted:
            raise serializers.ValidationError('Рецепта нет в избранном')
        return Response(status=status.HTTP_204_NO_CONTENT)


class ShoppingCartAPIView(APIView):
    """Вьюсет для работы с корзиной покупок."""

    permission_classes = (IsAuthenticated,)
    http_method_names = ('get', 'post', 'delete')

    def get_object(self):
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
        serializer = ShoppingCartSerializer(
            data={'user': request.user.pk, 'recipe': self.get_object().pk},
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request, id):
        deleted, _ = ShoppingCart.objects.filter(
            user=self.request.user, recipe=self.get_object()
        ).delete()
        if not deleted:
            raise serializers.ValidationError('Рецепта нет в корзине')
        return Response(status=status.HTTP_204_NO_CONTENT)
