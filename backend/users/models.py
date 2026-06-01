from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models

from users.validators import username_not_in_reserved_names


class User(AbstractUser):
    """Модель пользователя."""

    email = models.EmailField(
        max_length=settings.EMAIL_MAX_LENGTH, verbose_name='e-mail',
        unique=True
    )
    username = models.CharField(
        max_length=settings.USERNAME_MAX_LENGTH, unique=True,
        validators=(
            UnicodeUsernameValidator(), username_not_in_reserved_names
        ),
        verbose_name='Имя пользователя'
    )
    first_name = models.CharField(
        max_length=settings.FIRST_NAME_MAX_LENGTH, verbose_name='Имя'
    )
    last_name = models.CharField(
        max_length=settings.LAST_NAME_MAX_LENGTH, verbose_name='Фамилия'
    )
    avatar = models.ImageField(
        upload_to='users_images/%Y/%m/%d', verbose_name='Аватар',
        blank=True
    )


class Subscription(models.Model):
    """Модель подписок."""

    follower = models.ForeignKey(
        User, related_name='followers', on_delete=models.CASCADE,
        verbose_name='Подписчик'
    )
    following = models.ForeignKey(
        User, related_name='following', on_delete=models.CASCADE,
        verbose_name='Автор'
    )

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        constraints = [
            models.UniqueConstraint(
                fields=('follower', 'following'),
                name='%(app_label)s_%(class)s_unique_follow'
            ),
            models.CheckConstraint(
                name='%(app_label)s_%(class)s_prevent_self_follow',
                condition=~models.Q(follower=models.F('following'))
            )
        ]
    
    def __str__(self):
        return ''


class Favourite(models.Model):
    """Модель избранного."""

    user = models.ForeignKey(
        User, related_name='recipes_favorites', on_delete=models.CASCADE,
        verbose_name='Пользователи'
    )
    recipe = models.ForeignKey(
        'food.Recipe', related_name='users_favorites', on_delete=models.CASCADE,
        verbose_name='Рецепты'
    )

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранные'
        unique_together = ('user', 'recipe')
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'recipe'),
                name='%(app_label)s_%(class)s_unique_favourite'
            ),
        ]
    
    def __str__(self):
        return ''


class ShoppingCart(models.Model):
    """Модель корзины покупок."""

    user = models.ForeignKey(
        User, related_name='shopping_cart', on_delete=models.CASCADE,
        verbose_name='Пользователь'
    )
    recipe = models.ForeignKey(
        'food.Recipe', related_name='shopping_cart', on_delete=models.CASCADE,
        verbose_name='Рецепт'
    )

    class Meta:
        verbose_name = 'Список покупок'
        verbose_name_plural = 'Списки покупок'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'recipe'),
                name='%(app_label)s_%(class)s_unique_favourite'
            ),
        ]
    
    def __str__(self):
        return ''

