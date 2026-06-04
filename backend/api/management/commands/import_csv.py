import csv
from pathlib import Path
import random

from django.core.management.base import BaseCommand
from django.utils.crypto import get_random_string

from food.models import (
    Ingredient, Recipe, RecipeIngredient, Tag, RecipeTag
)
from users.models import User


class Command(BaseCommand):
    """Комманда для загрузки начальных данных в БД."""

    help = 'Импорт данных из CSV'
    FIRST_USER_ID = 10
    SECOND_USER_ID = 11
    TAGS = ['Завтрак', 'Обед', 'Ужин', 'Вкусно', 'Быстро']

    def handle(self, *args, **kwargs):
        path = Path(__file__).parent.parent / 'test_data'
        self.create_users(path)
        self.import_ingredients(path)
        self.import_recipes(path)
        self.import_recipeingredients(path)
        self.create_tags()
        self.match_tags_with_recipes()
        self.stdout.write(self.style.SUCCESS('Готово!'))

    def create_users(self, path):
        password = get_random_string(length=12)
        first_user, _ = User.objects.get_or_create(
            id=self.FIRST_USER_ID, username='first_user',
            first_name='Don', last_name='Cage',
            email='first_user@mail.com'
        )
        second_user, _ = User.objects.get_or_create(
            id=self.SECOND_USER_ID, username='second_user',
            first_name='Mikki', last_name='Rurk',
            email='second_user@mail.com'
        )
        first_user.set_password(password)
        first_user.save()
        second_user.set_password(password)
        second_user.save()
        self.stdout.write('✅ Users')

    def import_ingredients(self, path):
        ingredients = []
        with open(f'{path}/ingredients.csv', encoding='utf-8') as file:
            for row in csv.DictReader(file):
                ingredients.append(
                    Ingredient(
                        id=row.get('id'),
                        name=row.get('name'),
                        measurement_unit=row.get('measurement_unit')
                    )
                )
        Ingredient.objects.bulk_create(ingredients)
        self.stdout.write('✅ Ingredients')

    def import_recipes(self, path):
        recipes = []
        with open(f'{path}/recipes.csv', encoding='utf-8') as file:
            for row in csv.DictReader(file):
                recipes.append(
                    Recipe(
                        id=row.get('id'),
                        author_id=row.get('author'),
                        name=row.get('name'),
                        text=row.get('text'),
                        cooking_time=row.get('cooking_time')
                    )
                )
        Recipe.objects.bulk_create(recipes)
        self.stdout.write('✅ Recipes')

    def import_recipeingredients(self, path):
        data = []
        with open(f'{path}/recipe-ingredients.csv', encoding='utf-8') as file:
            for row in csv.DictReader(file):
                data.append(
                    RecipeIngredient(
                        recipe_id=row.get('recipe_id'),
                        ingredient_id=row.get('ingredient_id'),
                        amount=row.get('amount'),
                    )
                )
        RecipeIngredient.objects.bulk_create(data)
        self.stdout.write('✅ RecipeIngredient')

    def create_tags(self):
        tags = [Tag(name=tag) for tag in self.TAGS]
        Tag.objects.bulk_create(tags)
        self.stdout.write('✅ Tags')

    def match_tags_with_recipes(self):
        tags = list(Tag.objects.all())
        recipes = list(Recipe.objects.all())
        data = []
        for _ in range(len(recipes) - 1):
            data.append(
                RecipeTag(
                    recipe=random.choice(recipes), tag=random.choice(tags)
                )
            )
        RecipeTag.objects.bulk_create(data, ignore_conflicts=True)
        self.stdout.write('✅ Match tags with recipes')
