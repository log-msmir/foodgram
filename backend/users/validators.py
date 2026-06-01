from django.conf import settings
from django.core.exceptions import ValidationError


def username_not_in_reserved_names(value):
    """Проверяет запрещено ли использовать данное имя пользователя."""

    if value in settings.RESERVED_NAMES:
        raise ValidationError(
            f'{value} - запрещено использовать в качестве имени пользователя.'
        )
