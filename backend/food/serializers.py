from rest_framework import serializers
from django.db import transaction

from .models import Ingredient, Recipe, RecipeIngredient, RecipeTag, Tag
from core.fields import Base64ImageField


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


class RecipeTagSerializer(serializers.ModelSerializer):
    """Сериализатор промежуточной таблицы для рецептов и тегов."""

    id = serializers.IntegerField(source='tag.id')
    name = serializers.CharField(source='tag.name')
    slug = serializers.CharField(source='tag.slug')

    class Meta:
        model = RecipeTag
        fields = ('id', 'name', 'slug')


class RecipeDetailSerializer(serializers.ModelSerializer):
    """Сериализатор развернутой информации по рецептам."""

    tags = RecipeTagSerializer(many=True)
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

    def get_author(self, obj):
        from users.serializers import UserSerializer
        return UserSerializer(obj.author, context=self.context).data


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
        tags =  data.get('tags')
        if len(tags) > len(set(tags)):
            raise serializers.ValidationError(
                {'tags': 'Обнаружены дубликаты тегов в запросе'}
            )
        return data

    @transaction.atomic
    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        ingredients = validated_data.pop('ingredients', [])
        recipe = Recipe.objects.create(**validated_data)
        if tags:
            RecipeTag.objects.bulk_create(
                [RecipeTag(recipe=recipe, tag=tag) for tag in tags]
            )
        if ingredients:
            RecipeIngredient.objects.bulk_create(
                [RecipeIngredient(
                    recipe=recipe,
                    ingredient=item['ingredient'],
                    amount=item['amount']
                ) for item in ingredients]
            )
        return recipe

    @transaction.atomic
    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        ingredients = validated_data.pop('ingredients', None)
        if tags:
            RecipeTag.objects.filter(recipe_id=instance.pk).delete()
            RecipeTag.objects.bulk_create(
                [RecipeTag(recipe=instance, tag=tag) for tag in tags]
            )
        if ingredients:
            RecipeIngredient.objects.filter(recipe_id=instance.pk).delete()
            RecipeIngredient.objects.bulk_create(
                [RecipeIngredient(
                    recipe=instance,
                    ingredient=item['ingredient'],
                    amount=item['amount']
                ) for item in ingredients]
            )
        for field, data in validated_data.items():
            if data is not None:
                instance.field = data
        instance.save()
        return instance
