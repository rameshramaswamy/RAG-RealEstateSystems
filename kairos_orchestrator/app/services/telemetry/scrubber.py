import re

class PIIScrubber:
    # Compile regex for Emails and Phone Numbers
    EMAIL_REGEX = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
    PHONE_REGEX = re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b')

    @staticmethod
    def scrub(text: str) -> str:
        if not text: return ""
        text = PIIScrubber.EMAIL_REGEX.sub("[EMAIL]", text)
        text = PIIScrubber.PHONE_REGEX.sub("[PHONE]", text)
        return text