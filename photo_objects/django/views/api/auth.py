from uuid import UUID

from django.http import HttpRequest, HttpResponse

from photo_objects.django import api
from photo_objects.django.api.utils import (
    JsonProblem,
)


def has_permission(request: HttpRequest):
    '''Check if user has permission to access photo in given path.

    This view is used with nginx `auth_request` directive and will thus return
    403 status code in all error situations instead of a more suitable status
    code.
    '''
    path = request.GET.get('path')
    try:
        raw_size, album_key, photo_key = path.lstrip('/').split('/')
    except (AttributeError, ValueError):
        return HttpResponse(status=403)

    try:
        if album_key == "_uuid":
            try:
                photo_uuid = UUID(photo_key)
            except ValueError:
                return HttpResponse(status=403)
            api.check_photo_access_by_uuid(request, photo_uuid, raw_size)
        else:
            api.check_photo_access(request, album_key, photo_key, raw_size)
        return HttpResponse(status=204)
    except JsonProblem:
        return HttpResponse(status=403)
