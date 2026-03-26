from djoser import email


class ActivationEmail(email.ActivationEmail):
    template_name = 'core/ActivationEmail.html'


class ConfirmationEmail(email.ConfirmationEmail):
    template_name = 'core/ConfirmActivationEmail.html'


class PasswordResetEmail(email.PasswordResetEmail):
    template_name = 'core/PasswordResetEmail.html'
