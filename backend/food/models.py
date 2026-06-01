from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from pytils.translit import slugify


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
        validators=(MinValueValidator(1),), verbose_name='Время приготовления'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Дата создания'
    )
    short_link = models.CharField(
        max_length=22, null=True, blank=True, verbose_name='Короткая ссылка'
    )


    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
    
    def __str__(self):
        return self.name
    

class Ingredient(models.Model):
    """Модель ингредиента."""

    class MeasurementUnit(models.TextChoices):
        GRAM = 'г', _('Грамм')
        KILOGRAM = 'кг', _('Килограм')
        MILLILITER = 'мл', ('Миллилитр')
        LITER = 'л', _('Литр')
        PIECES = 'шт.', _('Штуки')
        TEASPOON = 'ст. л.', _('Чайная ложка')
        DROP = 'капля', _('Капля')
        PIECE = 'кусок', _('Кусок')
        POT = 'банка', _('Банка')
        HANDFUL = 'горсть', _('Горсть')
        TWIG = 'веточка', _('Веточка')
        BREAD = 'батон', _('Батон')

    name = models.CharField(
        max_length=settings.INGREDIENT_NAME_MAX_LENGTH,
        verbose_name='Ингредиент'
    )
    measurement_unit = models.CharField(
        max_length=settings.MEASUREMENT_UNIT_MAX_LENGTH,
        choices=MeasurementUnit,
        verbose_name='Единица измерения'
    )

    class Meta:
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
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
    amount = models.PositiveIntegerField(
        verbose_name='Количество', validators=(MinValueValidator(1),)
    )

    class Meta:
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
        max_length=settings.TAG_NAME_MAX_LENGTH, unique=True, verbose_name='Тег'
    )
    slug = models.SlugField(
        max_length=settings.TAG_SLUG_MAX_LENGTH, unique=True, verbose_name='Слаг'
    )

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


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
        constraints = [
            models.UniqueConstraint(
                fields=('recipe', 'tag'),
                name='%(app_label)s_%(class)s_unique_recipe_and_tag'
            ),
        ]
