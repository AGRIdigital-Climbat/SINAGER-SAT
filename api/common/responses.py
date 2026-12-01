from api.response import SuccessResponse


def success_response(data=None, message="OK", total=None):
    return SuccessResponse(message=message, data=data, total=total)
