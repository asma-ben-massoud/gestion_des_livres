from chalice import BadRequestError
from helpers import messages


def get_book_filters(request):

    params = request.query_params or {}

    # Get pagination parameters
    page = params.get('page', '1')
    per_page = params.get('per_page', '5')

    # Validate page
    try:
        page = int(page)

        if page <= 0:
            raise BadRequestError(messages.INVALID_PAGE)

    except ValueError:
        raise BadRequestError(messages.INVALID_PAGE)

    # Validate per_page
    try:
        per_page = int(per_page)

        if per_page <= 0 or per_page > 100:
            raise BadRequestError(messages.INVALID_PER_PAGE)

    except ValueError:
        raise BadRequestError(messages.INVALID_PER_PAGE)

    # Get author filter
    author = params.get('author')

    # Get and validate year filter
    year = params.get('year')

    if year is not None:
        try:
            year = int(year)

        except ValueError:
            raise BadRequestError(messages.INVALID_YEAR)

    return {
        'page': page,
        'per_page': per_page,
        'author': author,
        'year': year
    }