from django.db.models import Sum
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.safestring import mark_safe

from .models import Subscription, Favourite, ShoppingCart
from food.models import Ingredient


User = get_user_model()


class FavoriteInline(admin.TabularInline):
    model = Favourite
    fk_name = 'user'
    extra = 0
    readonly_fields = ('recipe',)
    fields = ('recipe',)
    can_delete = False

    def has_add_permission(self, request, obj):
        return False


class SubscriptionInline(admin.TabularInline):
    model = Subscription
    fk_name = 'follower'
    extra = 0
    readonly_fields = ('following',)
    fields = ('following',)
    can_delete = False

    def has_add_permission(self, request, obj):
        return False


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('id', 'username', 'email', 'is_active', 'is_superuser')
    list_editable = ('is_active',)
    search_fields = ('username', 'email')
    list_filter = ('is_active', 'is_superuser')
    fieldsets = (
        ('Активность', {
            'fields': (
                'last_login', 'date_joined')
        }),
        ('Данные пользователя', {
            'fields': (
                'username', 'first_name', 'last_name', 'email', 'password',
                'avatar')
        }),
        ('Группы пользователя', {
            'fields': (
                'is_active', 'groups')
            }),
        ('Список покупок', {
        'fields': ('shopping_cart',)
        }),
    )
    readonly_fields = (
        'username', 'email', 'first_name', 'last_name',
        'avatar', 'last_login', 'date_joined', 'shopping_cart'
    )
    inlines = (FavoriteInline, SubscriptionInline)

    def shopping_cart(self, obj):
        cart = Ingredient.objects.filter(
            recipes__recipe__shopping_cart__user=obj
        ).annotate(amount=Sum('recipes__amount')).order_by('-amount')
        
        if not cart:
            return "Нет ингредиентов"
        
        return mark_safe(
            "<br>".join(
                [f"{i.name} - {i.amount} {i.measurement_unit}" for i in cart]
            )
        )
    shopping_cart.short_description = 'Ингредиенты'


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display =  list_display_links = ('id', 'follower', 'following')
    readonly_fields = ('follower', 'following')
    search_fields = ('follower__username', 'following__username')


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display_links = list_display = ('id', 'user', 'recipe')
    readonly_fields = ('user', 'recipe')
    search_fields = ('user__username', 'recipe__name')


@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    list_display = list_display_links = ('id', 'user', 'recipe')
    readonly_fields = ('user', 'recipe')
    search_fields = ('user__username', 'recipe__name')
