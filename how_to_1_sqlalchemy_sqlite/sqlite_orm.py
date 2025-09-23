"""
COMPLETE SQLAlchemy SQLite HOWTO
- Proper constraint handling with CHECK constraints
- Full CRUD operations
- Session management
- Error handling
"""
from sqlalchemy import create_engine, Column, Integer, Text, CheckConstraint
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import IntegrityError, DataError
import os

# 1. Setup - Remove old database to start fresh
DB_PATH = 'library.db'
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print("🗑️  Deleted old database file.")

# 2. Create Engine with verbose logging
engine = create_engine(f'sqlite:///{DB_PATH}', echo=True)

# 3. Base class for all models
Base = declarative_base()


# 4. Define Book Model with proper constraints
class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(Text, nullable=False)  # Use Text instead of String for SQLite
    author = Column(Text, nullable=False)
    year = Column(Integer, nullable=True)  # Optional field

    # Add CHECK constraints for data validation
    __table_args__ = (
        CheckConstraint("LENGTH(title) > 0 AND LENGTH(title) <= 100",
                        name="ck_title_length"),
        CheckConstraint("LENGTH(author) > 0 AND LENGTH(author) <= 50",
                        name="ck_author_length"),
        CheckConstraint("year IS NULL OR (year >= 1000 AND year <= 2100)",
                        name="ck_year_range"),
    )

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', author='{self.author}, year={self.year}')>"


# 5. Create all tables
Base.metadata.create_all(engine)

# 6. Create Session factory
Session = sessionmaker(bind=engine)


def create_book(title, author, year=None):
    """Create and return a new Book object with validation"""
    if not title or not author:
        raise ValueError("Title and author are required")
    if len(title) > 100:
        raise ValueError("Title must be 100 characters or less")
    if len(author) > 50:
        raise ValueError("Author must be 50 characters or less")
    if year and (year < 1000 or year > 2100):
        raise ValueError("Year must be between 1000 and 2100")

    return Book(title=title, author=author, year=year)


def demo_crud_operations():
    """Demonstrate complete CRUD operations"""
    session = Session()

    try:
        print("\n" + "=" * 50)
        print("CREATE OPERATIONS")
        print("=" * 50)

        # Create new books
        book1 = create_book("The Data Engineer's Handbook", "You", 2024)
        book2 = create_book("Python Mastery", "AI Assistant", 2023)

        session.add_all([book1, book2])
        session.commit()
        print("✅ Books created successfully!")

        print("\n" + "=" * 50)
        print("READ OPERATIONS")
        print("=" * 50)

        # Read all books
        all_books = session.query(Book).all()
        print("All books:", all_books)

        # Read specific book
        found_book = session.query(Book).filter_by(title="Python Mastery").first()
        print("Found book:", found_book)

        # Read with conditions
        recent_books = session.query(Book).filter(Book.year >= 2023).all()
        print("Recent books (>= 2023):", recent_books)

        print("\n" + "=" * 50)
        print("UPDATE OPERATIONS")
        print("=" * 50)

        # Update a book
        if found_book:
            found_book.year = 2024
            session.commit()
            print("✅ Book updated successfully!")

            # Verify update
            updated_book = session.query(Book).filter_by(title="Python Mastery").first()
            print("Updated book:", updated_book)

        print("\n" + "=" * 50)
        print("DELETE OPERATION")
        print("=" * 50)

        # Delete a book
        book_to_delete = session.query(Book).filter_by(title="Python Mastery").first()
        if book_to_delete:
            session.delete(book_to_delete)
            session.commit()
            print("✅ Book deleted successfully!")

            # Verify deletion
            remaining_books = session.query(Book).all()
            print("Remaining books:", remaining_books)

    except IntegrityError as e:
        print(f"❌ Database integrity error: {e}")
        session.rollback()
    except ValueError as e:
        print(f"❌ Validation error: {e}")
        session.rollback()
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        session.rollback()
    finally:
        session.close()
        print("\nSession closed.")


def demo_error_cases():
    """Demonstrate error handling and constraint enforcement"""
    print("\n" + "=" * 50)
    print("ERROR CASE DEMONSTRATION")
    print("=" * 50)

    session = Session()

    # Test 1: Title too long
    try:
        long_title = "A" * 101  # 101 characters (limit is 100)
        book = create_book(long_title, "Test Author", 2024)
        session.add(book)
        session.commit()
    except Exception as e:
        print(f"✅ Caught long title error: {type(e).__name__}: {e}")
        session.rollback()

    # Test 2: Empty author
    try:
        book = create_book("Valid Title", "", 2024)
        session.add(book)
        session.commit()
    except Exception as e:
        print(f"✅ Caught empty author error: {type(e).__name__}: {e}")
        session.rollback()

    # Test 3: Invalid year
    try:
        book = create_book("Valid Title", "Valid Author", 999)  # Too early
        session.add(book)
        session.commit()
    except Exception as e:
        print(f"✅ Caught invalid year error: {type(e).__name__}: {e}")
        session.rollback()

    session.close()


def advanced_queries():
    """Demonstrate more advanced query techniques"""
    print("\n" + "=" * 50)
    print("ADVANCED QUERIES")
    print("=" * 50)

    session = Session()

    # Add some more books for demonstration (with some having the same year)
    books_data = [
        ("Deep Learning", "AI Researcher", 2022),
        ("Data Pipelines", "Data Engineer", 2023),
        ("Web Development", "Full Stack Dev", 2024),
        ("Machine Learning", "Data Scientist", 2022),  # Same year as Deep Learning
        ("Data Visualization", "Analyst", 2023),  # Same year as Data Pipelines
        ("API Design", "Backend Dev", 2024),  # Same year as Web Development
        ("Database Systems", "DBA", 2022),  # Same year as Deep Learning
    ]

    for title, author, year in books_data:
        session.add(create_book(title, author, year))
    session.commit()

    # Query 1: Order by year descending
    print("\n--- Books ordered by year (newest first) ---")
    ordered_books = session.query(Book).order_by(Book.year.desc()).all()
    for book in ordered_books:
        print(f"  {book.title} ({book.year})")

    # Query 2: Count books
    book_count = session.query(Book).count()
    print(f"\n--- Total books in database: {book_count} ---")

    # Query 3: Get specific columns only
    print("\n--- Book titles only ---")
    titles = session.query(Book.title).all()
    for title in titles:
        print(f"  {title[0]}")

    # NEW QUERY 4: GROUP BY - Count books year-wise
    print("\n--- GROUP BY: Book count by year ---")
    from sqlalchemy import func  # Import SQL functions

    year_counts = session.query(
        Book.year,
        func.count(Book.id).label('book_count')  # Count books per year
    ).filter(Book.year.isnot(None)  # Exclude books without year
             ).group_by(Book.year  # Group by year
                        ).order_by(Book.year.desc()  # Order by year descending
                                   ).all()

    for year, count in year_counts:
        print(f"  Year {year}: {count} book(s)")

    # NEW QUERY 5: GROUP BY with multiple aggregates
    print("\n--- GROUP BY: Year statistics ---")
    year_stats = session.query(
        Book.year,
        func.count(Book.id).label('total_books'),
        func.min(Book.title).label('first_book'),  # Alphabetically first title
        func.max(Book.title).label('last_book')  # Alphabetically last title
    ).filter(Book.year.isnot(None)
             ).group_by(Book.year
                        ).order_by(Book.year.desc()
                                   ).all()

    for year, total, first_book, last_book in year_stats:
        print(f"  Year {year}: {total} books, from '{first_book}' to '{last_book}'")

    # NEW QUERY 6: GROUP BY with HAVING clause (count > 1)
    print("\n--- GROUP BY with HAVING: Years with more than 1 book ---")
    popular_years = session.query(
        Book.year,
        func.count(Book.id).label('book_count')
    ).filter(Book.year.isnot(None)
             ).group_by(Book.year
                        ).having(func.count(Book.id) > 1  # HAVING clause filters groups
                                 ).order_by(Book.year.desc()
                                            ).all()

    for year, count in popular_years:
        print(f"  Year {year}: {count} books (popular year!)")

    session.close()


if __name__ == "__main__":
    print("🚀 SQLAlchemy SQLite Complete CRUD Demonstration")
    print("📚 Building a simple library management system")

    # Run all demonstrations
    demo_crud_operations()
    demo_error_cases()
    advanced_queries()

    print("\n" + "=" * 50)
    print("🎉 DEMONSTRATION COMPLETE!")
    print("=" * 50)
    print("\nKey concepts demonstrated:")
    print("✅ CREATE - Adding new records with validation")
    print("✅ READ - Various query methods (all, filter, order)")
    print("✅ UPDATE - Modifying existing records")
    print("✅ DELETE - Removing records")
    print("✅ Error handling with proper session management")
    print("✅ Data validation with CHECK constraints")
    print("✅ Advanced query techniques")