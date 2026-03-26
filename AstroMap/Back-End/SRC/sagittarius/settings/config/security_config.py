from os import getenv
from datetime import timedelta

SIMPLE_JWT = {
    'ALGORITHM': "HS256",
    'AUTH_HEADER_TYPES': ('JWT',),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
}

DJOSER = {
    # Re-Enter important fields
    'USER_CREATE_PASSWORD_RETYPE': True,

    # Email Password Reset Configuration
    'PASSWORD_RESET_CONFIRM_RETYPE': True,
    'PASSWORD_RESET_SHOW_EMAIL_NOT_FOUND ': True,
    'PASSWORD_RESET_CONFIRM_URL': 'auth/password/reset/confirm/{uid}/{token}',

    # Email Activation Configuration
    'SEND_ACTIVATION_EMAIL': True,
    'ACTIVATION_URL': 'auth/activate/{uid}/{token}',

    # Email templates configuration
    'EMAIL': {
        'activation': 'core.email.ActivationEmail',
        # 'confirmation': 'core.email.ConfirmationEmail',
        'password_reset': 'core.email.PasswordResetEmail',
    }
}
