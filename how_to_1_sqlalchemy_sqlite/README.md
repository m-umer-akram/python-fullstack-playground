SQLAlchemy with SQLite - Complete Guide

This module provides a comprehensive introduction to SQLAlchemy ORM with SQLite, covering everything from basic CRUD operations to advanced relationships and query patterns.
📁 File Structure
text

how_to_1_sqlalchemy_sqlite/
├── requirements.txt              # Project dependencies
├── sqlite_orm_complete.py       # Basic CRUD operations with constraints
├── sqlite_orm_relationships.py  # Advanced relationships (One-to-Many, Many-to-Many)
└── README.md                    # This file

🚀 Quick Start
Prerequisites

    Python 3.7+

    pip (Python package manager)

Installation
bash

# Navigate to the project directory
cd how_to_1_sqlalchemy_sqlite

# Create and activate virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

📚 Tutorial Files
1. Basic CRUD Operations (sqlite_orm_complete.py)

Concepts Covered:

    Database engine setup and configuration

    Model definition with constraints

    Complete CRUD (Create, Read, Update, Delete) operations

    Data validation with CHECK constraints

    Error handling and session management

    Advanced queries with GROUP BY, HAVING, and aggregate functions

Key Features:

    Proper constraint handling (CHECK constraints for data validation)

    Session lifecycle management (commit/rollback patterns)

    Complex query building with SQLAlchemy's fluent API

    Aggregate functions (COUNT, MIN, MAX) with GROUP BY

Run the example:
bash

python sqlite_orm_complete.py

2. Advanced Relationships (sqlite_orm_relationships.py)

Concepts Covered:

    One-to-Many relationships (Author → Books)

    Many-to-Many relationships (Books ↔ Categories)

    Foreign Key constraints

    Association tables for Many-to-Many relationships

    Bidirectional relationship navigation

    Cascade operations (automatic deletion of related objects)

    Complex joins across multiple relationships

Key Features:

    Relationship definitions with relationship() and back_populates

    Association table configuration

    Querying relationships in both directions

    Cascade delete operations

    Advanced join queries across multiple tables

Run the example:
bash

python sqlite_orm_relationships.py

🗃️ Database Models
Basic Models (from sqlite_orm_complete.py)
python

class Book(Base):
    __tablename__ = 'books'
    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    author = Column(Text, nullable=False)
    year = Column(Integer, nullable=True)

Advanced Models with Relationships (from sqlite_orm_relationships.py)
python

# One-to-Many: Author -> Books
class Author(Base):
    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False, unique=True)
    books = relationship("Book", back_populates="author")

# Many-to-Many: Books <-> Categories
class Book(Base):
    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('authors.id'))
    author = relationship("Author", back_populates="books")
    categories = relationship("Category", secondary=book_category_association)

class Category(Base):
    id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False, unique=True)
    books = relationship("Book", secondary=book_category_association)

🔧 Key SQLAlchemy Concepts Demonstrated
Session Management

    Proper session lifecycle

    Transaction management (commit/rollback)

    Connection pooling

Data Integrity

    CHECK constraints for business logic

    NOT NULL constraints

    Unique constraints

    Foreign Key constraints

Query Patterns

    Basic filtering (.filter(), .filter_by())

    Complex joins (.join())

    Aggregation (.group_by(), func.count())

    Sorting (.order_by())

    Eager loading of relationships

Relationship Patterns

    One-to-Many: Single parent to multiple children

    Many-to-Many: Multiple associations through join tables

    Bidirectional navigation: Access related objects from both sides

    Cascade operations: Automatic persistence of related objects

🎯 Learning Path
Beginner Level

    Start with sqlite_orm_complete.py to understand basic CRUD operations

    Experiment with different query patterns

    Practice error handling scenarios

Intermediate Level

    Move to sqlite_orm_relationships.py for relationship concepts

    Understand foreign keys and relationship configuration

    Practice complex queries involving joins

Advanced Level

    Modify the models to add new relationships

    Implement additional business logic in constraints

    Experiment with different loading strategies (lazy vs eager loading)

💡 Best Practices Demonstrated
Code Organization

    Separation of concerns (models vs operations)

    Proper error handling patterns

    Session management best practices

Database Design

    Meaningful constraint definitions

    Proper use of foreign keys

    Efficient relationship configuration

SQLAlchemy Specific

    Use of Text type instead of String for SQLite compatibility

    Proper __table_args__ syntax for constraints

    Correct relationship configuration with back_populates

🐛 Common Issues and Solutions
Constraint Violations

    Issue: Data longer than CHECK constraints allow

    Solution: The examples demonstrate proper error handling for constraint violations

Relationship Errors

    Issue: DetachedInstanceError when accessing relationships after session close

    Solution: Examples show proper session scope management

SQLite Specific Issues

    Issue: VARCHAR limitations in STRICT tables

    Solution: Using Text type for better SQLite compatibility

🔄 Next Steps

After mastering this module, proceed to:

    HOW TO 2: SQLAlchemy with PostgreSQL (same concepts, different database)

    HOW TO 3: MongoDB with MongoEngine (NoSQL alternative)

    HOW TO 4: Building REST APIs with Flask and SQLAlchemy

📖 Additional Resources

    SQLAlchemy Official Documentation

    SQLAlchemy ORM Tutorial

    SQLite Documentation

🤝 Contributing

Feel free to extend these examples:

    Add new model relationships

    Implement additional query patterns

    Create more complex business logic examples

📄 License

This educational material is provided for learning purposes. Feel free to use and modify as needed for your SQLAlchemy learning journey.

Happy Coding! 🚀 Continue your journey to becoming a full-stack Python developer!