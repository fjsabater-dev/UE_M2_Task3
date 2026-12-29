from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context) # Default DRF response

    if isinstance(exc, ValidationError):
        codes = exc.get_codes() # e.g. {"email": ["unique"], "age": ["max_value"]}
        if isinstance(codes, dict):
            codes = [code for field_codes in codes.values() for code in field_codes] # Flatten into a single list

        # 409 only if every error is a duplicate, 422 for any other invalid data
        response.status_code = 409 if all(code == "unique" for code in codes) else 422

    return response
