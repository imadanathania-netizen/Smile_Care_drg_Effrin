from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    def decorator(view_function):
        @login_required
        @wraps(view_function)
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied(
                    "Anda tidak memiliki izin untuk membuka halaman ini."
                )

            return view_function(request, *args, **kwargs)

        return wrapper

    return decorator