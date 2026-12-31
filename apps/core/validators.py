from django.core.exceptions import ValidationError

MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


def validate_image_size(image):
    if image.size > MAX_IMAGE_SIZE:
        raise ValidationError(
            'Image size cannot exceed 5 MB.'
        )