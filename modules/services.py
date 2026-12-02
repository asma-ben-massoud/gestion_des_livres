from modules.database import SessionLocal
from modules.models import Book
from helpers import messages

def book_to_dict(book):
    return {
        'id': book.id,
        'title': book.title,
        'author': book.author,
        'year': book.year,
        'isbn': book.isbn
    }


def get_books(page=1, per_page=5, author=None, year=None):
    session = SessionLocal()

    try:
        query = session.query(Book)

        # Filter by author
        if author:
            query = query.filter(Book.author.ilike(f"%{author}%"))

        # Filter by publication year
        if year is not None:
            query = query.filter(Book.year == year)

        # Count books after applying filters
        total_books = query.count()

        # Apply pagination
        offset = (page - 1) * per_page

        books = (
            query.order_by(Book.id)
            .offset(offset)
            .limit(per_page)
            .all()
        )

        return books, total_books

    except Exception as e:
        print(f"{messages.ERROR_RETRIEVING_BOOKS}: {e}")
        return None, None

    finally:
        session.close()

def add_book(title, author, year=None, isbn=None):
    session = SessionLocal()

    try:
        new_book = Book(
            title=title,
            author=author,
            year=year,
            isbn=isbn
        )

        session.add(new_book)
        session.commit()
        session.refresh(new_book)

        return new_book

    except Exception as e:
        session.rollback()
        print(f"Error adding book: {e}")
        raise

    finally:
        session.close()

def get_book_by_id(book_id):
    session = SessionLocal()
    try:
        
        book = session.query(Book).filter(Book.id == book_id).first()
        print(book)
        return book
    except Exception as e:
        print(f"Error retrieving book by id: {e}")
        return None
    finally:
        session.close()

def update_book(book_id, title=None, author=None, year=None, isbn=None):
    session = SessionLocal()
    try:
        
        book = session.query(Book).filter(Book.id == book_id).first()
        if not book:
            return None
        if title is not None:
            book.title = title
        if author is not None:
            book.author = author
        if year is not None:
            book.year = year
        if isbn is not None:
            book.isbn = isbn
        session.commit()
        session.refresh(book)
        return book
    except Exception as e:
        print(f"Error updating book: {e}")
        return None
    finally:
        session.close()


def delete_book(book_id):
    session = SessionLocal()

    try:
        book = session.query(Book).filter(Book.id == book_id).first()

        if not book:
            return False

        session.delete(book)
        session.commit()

        return True

    except Exception as e:
        session.rollback()
        print(f"Error deleting book: {e}")
        raise

    finally:
        session.close()