from django.db import transaction
from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers

from food.models import Ingredient, Recipe, RecipeIngredient, RecipeTag, Tag
import api.users.serializers as users_serializers


class TagSerializer(serializers.ModelSerializer):
    """Сериализатор тегов."""

    class Meta:
        model = Tag
        fields = ('id', 'name', 'slug')


class IngredientSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиентов."""

    class Meta:
        model = Ingredient
        fields = ('id', 'name', 'measurement_unit')


class RecipeIngredientSerializer(serializers.ModelSerializer):
    """Сериализатор промежуточной таблицы для рецептов и ингредиентов."""

    id = serializers.PrimaryKeyRelatedField(
        queryset=Ingredient.objects.all(), source='ingredient',
    )
    name = serializers.CharField(
        source='ingredient.name', read_only=True
    )
    measurement_unit = serializers.CharField(
        source='ingredient.measurement_unit', read_only=True
    )

    class Meta:
        model = RecipeIngredient
        fields = ('id', 'name', 'measurement_unit', 'amount')


class RecipeDetailSerializer(serializers.ModelSerializer):
    """Сериализатор развернутой информации по рецептам."""

    tags = serializers.SerializerMethodField()
    author = serializers.SerializerMethodField()
    ingredients = RecipeIngredientSerializer(many=True)
    is_favorited = serializers.BooleanField(read_only=True)
    is_in_shopping_cart = serializers.BooleanField(read_only=True)

    class Meta:
        model = Recipe
        fields = (
            'id', 'tags', 'author', 'ingredients', 'is_favorited',
            'is_in_shopping_cart', 'name', 'image', 'text', 'cooking_time'
        )

    def get_tags(self, obj):
        tags = Tag.objects.filter(recipes__recipe=obj)
        return TagSerializer(tags, many=True).data

    def get_author(self, obj):
        return (
            users_serializers.UserSerializer(
                obj.author, context=self.context
            ).data
        )

class RecipeCompactSerializer(serializers.ModelSerializer):
    """Сериализатор сжатой информации по рецептам."""

    class Meta:
        model = Recipe
        fields = ('id', 'name', 'image', 'cooking_time')


class RecipeWriteSerializer(serializers.ModelSerializer):
    """Сериализатор для сохранения рецептов."""

    ingredients = RecipeIngredientSerializer(many=True)
    tags = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Tag.objects.all()
    )
    image = Base64ImageField()

    class Meta:
        model = Recipe
        fields = (
            'ingredients', 'tags', 'image', 'name', 'text', 'cooking_time'
        )

    def to_representation(self, instance):
        serializer_data = RecipeDetailSerializer(
            instance, context=self.context
        ).data
        serializer_data['is_favorited'] = False
        serializer_data['is_in_shopping_cart'] = False
        return serializer_data

    def validate_image(self, value):
        if not value:
            raise serializers.ValidationError(
                'Поле является обязательным'
            )
        return value

    def validate(self, data):
        data = super().validate(data)
        ingredients = data.get('ingredients')
        tags = data.get('tags')
        if not ingredients:
            raise serializers.ValidationError(
                {'ingredients': 'Поле является обязательным'}
            )
        ingredients = [
            ingredient.get('ingredient') for ingredient in ingredients
        ]
        if len(ingredients) > len(set(ingredients)):
            raise serializers.ValidationError(
                {'ingredients': 'Обнаружены дубликаты ингредиентов в запросе'}
            )
        if not tags:
            raise serializers.ValidationError(
                {'tags': 'Поле является обязательным'}
            )
        tags = data.get('tags')
        if len(tags) > len(set(tags)):
            raise serializers.ValidationError(
                {'tags': 'Обнаружены дубликаты тегов в запросе'}
            )
        return data
    
    def add_tags(self, instance, tags, update=False):
        if update:
            RecipeTag.objects.filter(recipe_id=instance.pk).delete()
        RecipeTag.objects.bulk_create(
            [RecipeTag(recipe=instance, tag=tag) for tag in tags]
        )

    def add_ingredients(self, instance, ingredients, update=False):
        if update:
            RecipeIngredient.objects.filter(recipe_id=instance.pk).delete()
        RecipeIngredient.objects.bulk_create(
            [RecipeIngredient(
                recipe=instance,
                ingredient=item['ingredient'],
                amount=item['amount']) for item in ingredients]
        )

    @transaction.atomic
    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        ingredients = validated_data.pop('ingredients', [])
        recipe = Recipe.objects.create(**validated_data)
        self.add_tags(recipe, tags)
        self.add_ingredients(recipe, ingredients)
        return recipe

    @transaction.atomic
    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        ingredients = validated_data.pop('ingredients', None)
        if tags:
            self.add_tags(instance, tags, update=True)
        if ingredients:
            self.add_ingredients(instance, ingredients, update=True)
        return super().update(instance, validated_data)
