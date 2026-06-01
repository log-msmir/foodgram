from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from .models import Subscription
from core.fields import Base64ImageField
from food.models import Ingredient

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
        if user.is_authenticated:
            return Subscription.objects.filter(
                follower=user, following=obj
            ).exists()
        return False


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Сериализатор регистрации пользователей."""

    password = serializers.CharField(
        write_only=True, required=True, validators=(validate_password,)
    )

    class Meta:
        model = User
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name', 'password'
        )

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(
             **validated_data, password=password
        )
        return user


class PasswordChangeSerializer(serializers.ModelSerializer):
    """Сериализатор смены пароля."""

    current_password = serializers.CharField(
        write_only=True, required=True
    )
    new_password = serializers.CharField(
        write_only=True, required=True, validators=(validate_password,)
    )

    class Meta:
        model = User
        fields = ('current_password', 'new_password')
    
    def validate(self, data):
        data = super().validate(data)
        if data['current_password'] == data['new_password']:
            raise serializers.ValidationError(
                'Данный пароль уже используется'
            )
        return data

    def validate_current_password(self, value):
        user = User.objects.get(email=self.context.get('request').user.email)
        is_valid = user.check_password(value)
        if not is_valid:
            raise serializers.ValidationError(
                {'current_password': 'Введены неверные данные'}
            )
        return value

    def update(self, instance, validated_data):
        if instance is not None and isinstance(instance, User):
            instance.set_password(validated_data['new_password'])
            instance.save()
        return instance


class UserAvatarSerializer(serializers.ModelSerializer):
    """Сериализатор изображения пользователя."""

    avatar = Base64ImageField()

    class Meta:
        model = User
        fields = ('avatar',)


class UserSubscriptionSerializer(serializers.ModelSerializer):
    """Сериализатор подписок пользователей."""

    recipes = serializers.SerializerMethodField()
    is_subscribed = serializers.BooleanField(read_only=True)
    recipes_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name',
            'is_subscribed', 'recipes',  'avatar', 'recipes_count',
        )

    def get_recipes(self, obj):
        from food.serializers import RecipeCompactSerializer

        request = self.context.get('request')
        limit = int(request.query_params.get('recipes_limit', 0))
        recipes = obj.recipes.all()
        if limit:
            recipes = recipes[:limit if limit else None]

        return RecipeCompactSerializer(
            recipes, many=True, context={'request': request}
        ).data


class ShoppingCartSerializer(serializers.ModelSerializer):
    """Сериализатор корзины покупок."""

    amount = serializers.IntegerField()
    name = serializers.CharField()
    measurement_unit = serializers.CharField()

    class Meta:
        model = Ingredient
        fields = ('name', 'measurement_unit', 'amount')
