from rest_framework.exceptions import APIException

class TwitchError(APIException): # DRF turns it into a JSON response
    def __init__(self, status_code, detail):
        super().__init__(detail)
        self.status_code = status_code
