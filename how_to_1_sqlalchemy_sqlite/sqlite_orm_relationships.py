"""
SQLAlchemy SQLite HOWTO: RELATIONSHIPS
- One-to-Many: Author to Books
- Many-to-Many: Books to Categories through Catalog
- Foreign Key constraints
- Relationship loading strategies
"""

import os
from sqlalchemy import create_engine, Table, Column, CheckConstraint, ForeignKey, Text, Integer
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# 1. Setup
DB_PATH = "library_relationship.db"

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print(" Old database have been deleted.")

# 2. Create engine

engine = create_engine(f'sqlite:///{DB_PATH}',echo=True)
Base = declarative_base()

# 3. Define association table for Many-to-Many relationship
# This is a pure SQL table, not a Python class
book_category_association = Table(
    'book_categories', Base.metadata,
    Column('book_id', Integer, ForeignKey('books.id'), primary_key=True),
    Column('category_id', Integer, ForeignKey('categories.id'), primary_key=True)
)

# 3. Define Model with relationship
class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False, unique=True)
    country = Column(Text, nullable=True)

    # One-to-Many relationship: One Author has many Books
    books = relationship("Book", back_populates="author",
                        cascade="all, delete-orphan")

    __table_args__= (
        CheckConstraint("LENGTH(name) > 0 AND LENGTH(name) <= 100",
                        name="ck_author_name_length"),
    )
    def __repr__(self):
        return f"<Author(id={self.id}, name='{self.name}')>"


class Category(Base):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False, unique=True)
    description = Column(Text, nullable=True)

    # Many-to-Many relationship: Books associated with this Category
    books = relationship("Book", secondary=book_category_association,
                         back_populates="categories")

    __table_args__ = (
        CheckConstraint("LENGTH(name) > 0 AND LENGTH(name) <= 50",
                        name="ck_category_name_length"),
    )

    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}')>"

class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(Text, nullable=False)
    year = Column(Integer, nullable=True)

    # Foreign Key to Author (One-to-Many: Many side)
    author_id = Column(Integer, ForeignKey('authors.id'), nullable=False)

    # Relationship back to Author
    author = relationship("Author", back_populates="books")

    # Many-to-Many relationship to Categories
    categories = relationship("Category", secondary=book_category_association,
                              back_populates="books")

    __table_args__ = (
        CheckConstraint("LENGTH(title) > 0 AND LENGTH(title) <= 100",
                        name="ck_title_length"),
        CheckConstraint("year IS NULL OR (year >= 1000 AND year <= 2100)",
                        name="ck_year_range"),
    )

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', author_id={self.author_id})>"

# 5. Create all tables
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


def demo_relationships():
    """Demonstrate relationship operations"""
    session = Session()

    try:
        print("=" * 60)
        print("CREATING AUTHORS AND CATEGORIES")
        print("=" * 60)

        # Create authors
        author1 = Author(name="J.K. Rowling", country="UK")
        author2 = Author(name="George R.R. Martin", country="USA")

        # Create categories
        fiction = Category(name="Fiction", description="Imaginary stories")
        fantasy = Category(name="Fantasy", description="Magical worlds")
        thriller = Category(name="Thriller", description="Suspenseful stories")

        session.add_all([author1, author2, fiction, fantasy, thriller])
        session.commit()
        print("✅ Authors and Categories created!")

        print("\n" + "=" * 60)
        print("ONE-TO-MANY: AUTHOR -> BOOKS")
        print("=" * 60)

        # Create books and associate with authors
        book1 = Book(title="Harry Potter and the Philosopher's Stone", year=1997, author=author1)
        book2 = Book(title="Harry Potter and the Chamber of Secrets", year=1998, author=author1)
        book3 = Book(title="A Game of Thrones", year=1996, author=author2)

        # Add categories to books (Many-to-Many)
        book1.categories.extend([fiction, fantasy])
        book2.categories.extend([fiction, fantasy])
        book3.categories.extend([fiction, fantasy, thriller])

        session.add_all([book1, book2, book3])
        session.commit()
        print("✅ Books created with relationships!")

        print("\n" + "=" * 60)
        print("QUERYING RELATIONSHIPS")
        print("=" * 60)

        # Query author and access their books (One-to-Many)
        print("--- Books by J.K. Rowling ---")
        rowling = session.query(Author).filter_by(name="J.K. Rowling").first()
        for book in rowling.books:
            print(f"  {book.title} ({book.year})")

        # Query book and access its author (Many-to-One)
        print("\n--- Author of Harry Potter ---")
        hp_book = session.query(Book).filter_by(title="Harry Potter and the Philosopher's Stone").first()
        print(f"  {hp_book.title} was written by {hp_book.author.name}")

        # Query categories of a book (Many-to-Many)
        print("\n--- Categories for A Game of Thrones ---")
        got_book = session.query(Book).filter_by(title="A Game of Thrones").first()
        for category in got_book.categories:
            print(f"  {category.name}: {category.description}")

        # Query books in a category (Many-to-Many reverse)
        print("\n--- Books in Fantasy category ---")
        fantasy_cat = session.query(Category).filter_by(name="Fantasy").first()
        for book in fantasy_cat.books:
            print(f"  {book.title} by {book.author.name}")

        print("\n" + "=" * 60)
        print("ADVANCED RELATIONSHIP QUERIES")
        print("=" * 60)

        # Find all authors who wrote fantasy books
        print("--- Authors who wrote Fantasy books ---")
        fantasy_authors = (session.query(Author)
                           .join(Author.books)
                           .join(Book.categories)
                           .filter(Category.name == "Fantasy")
                           .distinct()
                           .all())

        for author in fantasy_authors:
            print(f"  {author.name} ({author.country})")

        # Count books per category
        print("\n--- Book count by category ---")
        from sqlalchemy import func
        category_counts = (session.query(Category.name, func.count(Book.id))
                           .join(Category.books)
                           .group_by(Category.name)
                           .order_by(func.count(Book.id).desc())
                           .all())

        for category_name, count in category_counts:
            print(f"  {category_name}: {count} books")

    except Exception as e:
        print(f"❌ Error: {e}")
        session.rollback()
        raise
    finally:
        session.close()


def demo_cascade_operations():
    """Demonstrate cascade behavior"""
    print("\n" + "=" * 60)
    print("CASCADE OPERATIONS")
    print("=" * 60)

    session = Session()

    try:
        # Create a new author with books
        new_author = Author(name="Test Author", country="Testland")
        new_book = Book(title="Test Book", year=2024, author=new_author)

        session.add(new_author)  # Book gets added automatically due to relationship!
        session.commit()
        print("✅ Author and Book created in single operation!")

        # Check what was created
        author = session.query(Author).filter_by(name="Test Author").first()
        print(f"Author has {len(author.books)} book(s): {author.books}")

        # Demonstrate delete cascade
        print("\n--- Deleting author (should cascade to books) ---")
        session.delete(author)
        session.commit()

        # Verify book was also deleted
        remaining_books = session.query(Book).filter_by(title="Test Book").count()
        print(f"Books with title 'Test Book' after author deletion: {remaining_books}")

    except Exception as e:
        print(f"❌ Error: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    print("🚀 SQLAlchemy Relationships Demonstration")
    print("📚 Building a library with Authors, Books, and Categories")

    demo_relationships()
    demo_cascade_operations()
