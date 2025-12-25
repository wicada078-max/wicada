from django.core.mail import send_mail, EmailMultiAlternatives
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

class Utils:
    @staticmethod
    def send_email(subject, template_name, recipient_list, request=None, uid = None, token=None, otp = None):
        """
        Sends an email with both plain-text and HTML content using a Django template.

        Args:
            subject (str): The subject of the email.
            template_name (str): Path to the HTML template for the email content.
            recipient_list (list): List of recipient email addresses.
            request (HttpRequest, optional): HTTP request object to fetch site details.
            token (str, optional): Optional token to include in the email context.

        Returns:
            bool: True if the email was sent successfully, False otherwise.
        """
        try:
            # Prepare email context
            context = {
                'site_name': get_current_site(request).name,
                'protocol': 'https' if request and request.is_secure() else 'http',
                'user_id': uid,
                'token': token,
                'otp' : otp
            }

            # Render the HTML and plain-text content
            html_message = render_to_string(template_name, context)
            plain_message = strip_tags(html_message)

            # Create the email
            message = EmailMultiAlternatives(
                subject=subject,
                body=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=recipient_list,
            )
            message.attach_alternative(html_message, "text/html")
            message.send()

            return True  # Email sent successfully

        except Exception as e:
            # Log the exception (replace 'print' with logging in production)
            print(f"Error sending email: {e}")
            return False
