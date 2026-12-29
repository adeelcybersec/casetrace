"""How django-allauth sends its emails: the confirmation link and the password reset."""

import logging
from smtplib import SMTPException

from allauth.account.adapter import DefaultAccountAdapter

logger = logging.getLogger("casetrace")


class AccountAdapter(DefaultAccountAdapter):
    def send_mail(self, template_prefix, email, context):
        """A mail server that is down must not break the sign-up itself.

        The account is still made, and the log says what kind of failure it was. Only the
        kind is logged: an SMTP error can hold the address, which is personal data.
        """
        try:
            super().send_mail(template_prefix, email, context)
        except (SMTPException, OSError) as error:
            kind = type(error).__name__
            logger.error("An account email (%s) could not be sent: %s", template_prefix, kind)
