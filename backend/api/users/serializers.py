from django.contrib.auth import get_user_model
from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers

from users.models import Subscription, Favourite, ShoppingCart
import api.food.serializers as food_serializers


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор модели пользователя."""

    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name',
            'is_subscribed', 'avatar',
        )
        read_only_fields = ('id', 'email')

    def get_is_subscribed(self, obj):
        user = self.context.get('request').user
        return bool(
            user and user.is_authenticated and Subscription.objects.filter(
                follower=user, following=obj).exists()
        )


class UserAvatarSerializer(serializers.ModelSerializer):
    """Сериализатор изображения пользователя."""

    avatar = Base64ImageField()

    class Meta:
        model = User
        fields = ('avatar',)


class UserSubscriptionSerializer(UserSerializer):
    """Сериализатор подписок пользователей."""

    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name',
            'is_subscribed', 'recipes', 'recipes_count', 'avatar'
        )

    def get_recipes_count(self, obj):
        return obj.recipes.count()

    def get_recipes(self, obj):
        request = self.context.get('request')
        recipes = obj.recipes.all()
        try:
            limit = int(request.query_params.get('recipes_limit', 0))
            if limit < 0:
                limit = 0
        except (ValueError, TypeError):
            limit = 0
        recipes = recipes[:limit if limit else None]

        return food_serializers.RecipeCompactSerializer(
            recipes, many=True, context={'request': request}
        ).data


class SubscriptionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Subscription
        fields = ('follower', 'following')

    def validate(self, data):
        follower, following = data.get('follower'), data.get('following')
        if follower == following:
            raise serializers.ValidationError(
                'Вы не можете подписываться на самого себя'
            )
        if Subscription.objects.filter(
            follower_id=follower, following_id=following
        ).exists():
            raise serializers.ValidationError(
                f'Вы уже подписаны на: {following}'
            )
        return data

    def save(self, **kwargs):
        return Subscription.objects.create(
            follower=self.validated_data.get('follower'),
            following=self.validated_data.get('following'),
        )

    def to_representation(self, instance):
        return UserSubscriptionSerializer(
            instance['following'],
            context=self.context
        ).data


class FavoriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Favourite
        fields = ('user', 'recipe')

    def validate(self, data):
        user, recipe = data.get('user'), data.get('recipe')
        if Favourite.objects.filter(user_id=user, recipe_id=recipe).exists():
            raise serializers.ValidationError(
                'Рецепт уже добавлен в избранное'
            )
        return data

    def save(self, **kwargs):
        return Favourite.objects.create(
            user=self.validated_data.get('user'),
            recipe=self.validated_data.get('recipe')
        )

    def to_representation(self, instance):
        return food_serializers.RecipeCompactSerializer(
            instance['recipe'], context=self.context
        ).data


class ShoppingCartSerializer(serializers.ModelSerializer):

    class Meta:
        model = ShoppingCart
        fields = ('user', 'recipe')

    def validate(self, data):
        user, recipe = data.get('user'), data.get('recipe')
        if ShoppingCart.objects.filter(
            user_id=user, recipe_id=recipe
        ).exists():
            raise serializers.ValidationError(
                'Рецепт уже добавлен в корзину'
            )
        return data

    def save(self, **kwargs):
        return ShoppingCart.objects.create(
            user=self.validated_data.get('user'),
            recipe=self.validated_data.get('recipe')
        )

    def to_representation(self, instance):
        return food_serializers.RecipeCompactSerializer(
            instance['recipe'], context=self.context
        ).data
