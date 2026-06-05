import string
import random

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
from django.urls import reverse


User = get_user_model()


class Recipe(models.Model):
    """Модель рецепта."""

    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='recipes',
        verbose_name='Автор'
    )
    name = models.CharField(
        max_length=settings.RECIPE_NAME_MAX_LENGTH, verbose_name='Название'
    )
    image = models.ImageField(
        upload_to='recipes_images/%Y/%m/%d', verbose_name='Изображение',
    )
    text = models.TextField(
        verbose_name='Описание'
    )
    cooking_time = models.PositiveSmallIntegerField(
        validators=(
            MinValueValidator(settings.COOKING_TIME_MIN_VALUE),
            MaxValueValidator(settings.COOKING_TIME_MAX_VALUE),
        ),
        verbose_name='Время приготовления'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Дата создания'
    )
    short_link = models.CharField(
        max_length=settings.SHORT_LINK_MAX_LENGTH, null=True, blank=True,
        verbose_name='Короткая ссылка'
    )

    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ('-created_at', 'name', 'cooking_time')

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.short_link:
            self.short_link = self.generate_short_link()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('recipes-detail', kwargs={'pk': self.pk})

    def generate_short_link(self):
        generated = False
        active_short_links = Recipe.objects.all().values_list(
            'short_link', flat=True
        )
        while not generated:
            short_link = ''.join(
                random.choice(string.ascii_letters + string.digits) for _ in
                range(settings.SHORT_LINK_MAX_LENGTH)
            )
            if short_link not in active_short_links:
                generated = True
        return short_link


class Ingredient(models.Model):
    """Модель ингредиента."""

    name = models.CharField(
        max_length=settings.INGREDIENT_NAME_MAX_LENGTH,
        verbose_name='Ингредиент'
    )
    measurement_unit = models.CharField(
        max_length=settings.MEASUREMENT_UNIT_MAX_LENGTH,
        verbose_name='Единица измерения'
    )

    class Meta:
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
        ordering = ('-pk', 'name')
        constraints = [
            models.UniqueConstraint(
                fields=('name', 'measurement_unit'),
                name='%(app_label)s_%(class)s_unique_name_and_measurement_unit'
            ),
        ]

    def __str__(self):
        return self.name


class RecipeIngredient(models.Model):
    """Промежуточная модель для ингредиентов связанных с рецептами."""

    recipe = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name='ingredients',
        verbose_name='Рецепт'
    )
    ingredient = models.ForeignKey(
        Ingredient, on_delete=models.CASCADE, related_name='recipes',
        verbose_name='Ингредиент'
    )
    amount = models.PositiveSmallIntegerField(
        verbose_name='Количество',
        validators=(
            MinValueValidator(settings.INGREDIENT_AMOUNT_MIN_VALUE),
            MaxValueValidator(settings.INGREDIENT_AMOUNT_MAX_VALUE)
        )
    )

    class Meta:
        verbose_name = 'Рецепт и ингредиент'
        verbose_name_plural = 'Рецепты и ингредиенты'
        ordering = ('-pk', 'amount')
        constraints = [
            models.UniqueConstraint(
                fields=('recipe', 'ingredient'),
                name='%(app_label)s_%(class)s_unique_recipe_and_ingredient'
            ),
        ]

    def __str__(self):
        return f'{self.recipe.name} - ингредиент № {self.ingredient.pk}'


class Tag(models.Model):
    """Модель тега."""

    name = models.CharField(
        max_length=settings.TAG_NAME_MAX_LENGTH, unique=True,
        verbose_name='Тег'
    )
    slug = models.SlugField(
        max_length=settings.TAG_SLUG_MAX_LENGTH, unique=True,
        verbose_name='Слаг'
    )

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ('-pk', 'name')

    def __str__(self):
        return self.name


class RecipeTag(models.Model):
    """Промежуточная модель для тегов связанных с рецептами."""

    recipe = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name='tags',
        verbose_name='Рецепт'
    )
    tag = models.ForeignKey(
        Tag, on_delete=models.CASCADE, related_name='recipes',
        verbose_name='Тег'
    )

    class Meta:
        verbose_name = 'Рецепт и тег'
        verbose_name_plural = 'Рецепты и теги'
        ordering = ('-pk', 'recipe_id')
        constraints = [
            models.UniqueConstraint(
                fields=('recipe', 'tag'),
                name='%(app_label)s_%(class)s_unique_recipe_and_tag'
            ),
        ]

    def __str__(self):
        return f'{self.recipe.name} - {self.tag.name}'
