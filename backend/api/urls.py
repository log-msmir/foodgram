from django.urls import include, path
from rest_framework.routers import SimpleRouter

from api.food import views as food_views
from api.users import views as user_views


router = SimpleRouter()
router.register(
    'users', user_views.UserViewSet, basename='users'
)
router.register(
    'tags', food_views.TagViewSet, basename='tags'
)
router.register(
    'ingredients', food_views.IngredientViewSet, basename='ingredients'
)
router.register(
    'recipes', food_views.RecipeViewSet, basename='recipes'
)

urlpatterns = [
    path(
        'users/subscriptions/',
        user_views.UserSubscribeAPIView.as_view(
            http_method_names=['get']
        )
    ),
    path(
        'users/<int:id>/subscribe/',
        user_views.UserSubscribeAPIView.as_view(
            http_method_names=['post', 'delete']
        )
    ),
    path(
        'recipes/<int:id>/favorite/',
        user_views.UserFavouriteAPIView.as_view()
    ),
    path(
        'recipes/<int:id>/shopping_cart/',
        user_views.ShoppingCartAPIView.as_view(
            http_method_names=['post', 'delete']
        )
    ),
    path(
        'recipes/download_shopping_cart/',
        user_views.ShoppingCartAPIView.as_view(
            http_method_names=['get']
        )
    ),
    path(
        'auth/', include('djoser.urls.authtoken')
    ),
    path(
        '', include(router.urls)
    ),
]
