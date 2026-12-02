from modules.services import get_books,add_book,book_to_dict,get_book_by_id,update_book,delete_book
from chalice import NotFoundError,UnauthorizedError,BadRequestError,ChaliceViewError
from modules.auth import authenticate_user, create_access_token,get_current_user
import math
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError
from modules.app_instance import app
from helpers import messages
from helpers.filters import get_book_filters
from modules.schema import BookCreate

@app.route('/login', methods=['POST'])
def login():

    user_data = app.current_request.json_body

    if not isinstance(user_data, dict):
        raise BadRequestError(messages.INVALID_REQUEST)

    username = user_data.get('username')
    password = user_data.get('password')

    if not username or not password:
        raise BadRequestError(messages.INVALID_CREDENTIALS)

    if not authenticate_user(username, password):
        raise UnauthorizedError(messages.INVALID_CREDENTIALS)

    token = create_access_token(username)

    return {
        "message": messages.LOGIN_SUCCESS,
        "access_token": token,
        "token_type": "bearer"
    }

@app.route('/books', methods=['GET'])
def get_all_books():

    # Extract and validate filters
    filters = get_book_filters(app.current_request)

    try:
        # Retrieve books using service
        books, total_books = get_books(**filters)

        if books is None:
            raise ChaliceViewError(messages.INTERNAL_SERVER_ERROR)

        total_pages = math.ceil(total_books / filters['per_page'])

        return {
            'books': [book_to_dict(book) for book in books],
            'pagination': {
                'page': filters['page'],
                'per_page': filters['per_page'],
                'total_books': total_books,
                'total_pages': total_pages
            },
            'filters': {
                'author': filters['author'],
                'year': filters['year']
            }
        }

    except ChaliceViewError:
        raise

    except Exception as e:
        print(f"Error retrieving books: {e}")
        raise ChaliceViewError(messages.INTERNAL_SERVER_ERROR)

@app.route('/books', methods=['POST'])
def add():

    # Check authentication
    get_current_user(app.current_request)

    book_data = app.current_request.json_body

    # Validate request body
    if not isinstance(book_data, dict):
        raise BadRequestError(messages.INVALID_REQUEST)

    # Validate book data with Pydantic
    try:
        book = BookCreate(**book_data)

    except ValidationError:
        raise BadRequestError(messages.TITLE_AUTHOR_REQUIRED)

    # Add book to database
    try:
        new_book = add_book(
            book.title,
            book.author,
            book.year,
            book.isbn
        )

        return {
            'message': messages.BOOK_ADDED,
            'book': book_to_dict(new_book)
        }

    except IntegrityError:
        raise BadRequestError(messages.DUPLICATE_ISBN)

    except Exception as e:
        print(f"Error adding book: {e}")
        raise ChaliceViewError(messages.INTERNAL_SERVER_ERROR)

    
@app.route('/books/{book_id}', methods=['GET'])
def get_book(book_id):

    # Validate book ID
    try:
        book_id = int(book_id)

        if book_id <= 0:
            raise BadRequestError(messages.INVALID_BOOK_ID)

    except ValueError:
        raise BadRequestError(messages.INVALID_BOOK_ID)

    # Retrieve book using service
    try:
        book = get_book_by_id(book_id)

        if book is None:
            raise NotFoundError(messages.BOOK_NOT_FOUND)

        return book_to_dict(book)

    except NotFoundError:
        raise

    except Exception as e:
        print(f"Error retrieving book: {e}")
        raise ChaliceViewError(messages.INTERNAL_SERVER_ERROR)

@app.route('/books/{book_id}', methods=['PUT'])
def update(book_id):

    request = app.current_request
    current_user = get_current_user(request)
    book_data = request.json_body
    
    book = update_book(
        int(book_id),
        title=book_data.get('title'),
        author=book_data.get('author'),
        year=book_data.get('year'),
        isbn=book_data.get('isbn')
    )

    if book is None:
        raise NotFoundError("Book not found or update failed")

    return {
        'message': 'Book updated successfully',
        'book': book_to_dict(book)
    }


@app.route('/books/{book_id}', methods=['DELETE'])
def delete_book_controller(book_id):

    # Check authentication
    get_current_user(app.current_request)

    # Validate book ID
    try:
        book_id = int(book_id)

        if book_id <= 0:
            raise BadRequestError(messages.INVALID_BOOK_ID)

    except ValueError:
        raise BadRequestError(messages.INVALID_BOOK_ID)

    # Delete book using service
    try:
        result = delete_book(book_id)

        if not result:
            raise NotFoundError(messages.BOOK_NOT_FOUND)

        return {
            'message': messages.BOOK_DELETED
        }

    except NotFoundError:
        raise

    except Exception as e:
        print(f"Error deleting book: {e}")
        raise ChaliceViewError(messages.INTERNAL_SERVER_ERROR)