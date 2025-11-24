#!/usr/bin/env python3
"""
Database Initialization Script

Creates initial data for the library system:
- Admin user
- Sample books
- Sample authors

Run this after running migrations:
    uv run python scripts/init_db.py
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.session import async_session
from app.crud.user import user_crud
from app.crud.author import author_crud
from app.crud.book import book_crud
from app.schemas.user import UserCreate
from app.schemas.author import AuthorCreate
from app.schemas.book import BookCreate


async def init_admin_user():
    """Create initial admin user."""
    async with async_session() as session:
        # Check if admin already exists
        admin = await user_crud.get_by_email(session, email="admin@library.com")
        
        if not admin:
            print("Creating admin user...")
            admin_in = UserCreate(
                email="admin@library.com",
                username="admin",
                password="admin123",  # Change in production!
                full_name="System Administrator"
            )
            admin = await user_crud.create(session, obj_in=admin_in)
            admin = await user_crud.make_admin(session, user=admin)
            await session.commit()
            print(f"✅ Admin user created: {admin.email}")
        else:
            print(f"ℹ️  Admin user already exists: {admin.email}")
        
        return admin


async def init_sample_data():
    """Create sample books and authors."""
    async with async_session() as session:
        # Check if data already exists
        authors = await author_crud.get_multi(session, skip=0, limit=1)
        if authors:
            print("ℹ️  Sample data already exists")
            return
        
        print("Creating sample authors...")
        
        # Create authors
        author1 = await author_crud.create(
            session,
            obj_in=AuthorCreate(
                name="J.K. Rowling",
                bio="British author, best known for the Harry Potter series.",
                nationality="British"
            )
        )
        
        author2 = await author_crud.create(
            session,
            obj_in=AuthorCreate(
                name="George Orwell",
                bio="English novelist and essayist, best known for 1984 and Animal Farm.",
                nationality="British"
            )
        )
        
        author3 = await author_crud.create(
            session,
            obj_in=AuthorCreate(
                name="Harper Lee",
                bio="American novelist best known for To Kill a Mockingbird.",
                nationality="American"
            )
        )
        
        await session.commit()
        print(f"✅ Created {3} sample authors")
        
        print("Creating sample books...")
        
        # Create books
        book1 = await book_crud.create_with_authors(
            session,
            obj_in=BookCreate(
                title="Harry Potter and the Philosopher's Stone",
                isbn="9780747532699",
                description="The first novel in the Harry Potter series.",
                category="Fantasy",
                total_copies=5,
                available_copies=5,
                author_ids=[author1.id]
            )
        )
        
        book2 = await book_crud.create_with_authors(
            session,
            obj_in=BookCreate(
                title="1984",
                isbn="9780451524935",
                description="A dystopian social science fiction novel.",
                category="Science Fiction",
                total_copies=3,
                available_copies=3,
                author_ids=[author2.id]
            )
        )
        
        book3 = await book_crud.create_with_authors(
            session,
            obj_in=BookCreate(
                title="To Kill a Mockingbird",
                isbn="9780061120084",
                description="A novel about racial injustice in the American South.",
                category="Fiction",
                total_copies=4,
                available_copies=4,
                author_ids=[author3.id]
            )
        )
        
        await session.commit()
        print(f"✅ Created {3} sample books")


async def main():
    """Run all initialization tasks."""
    print("🚀 Initializing database with sample data...")
    print("-" * 50)
    
    try:
        await init_admin_user()
        await init_sample_data()
        
        print("-" * 50)
        print("✅ Database initialization complete!")
        print()
        print("📋 Admin Credentials:")
        print("   Email: admin@library.com")
        print("   Password: admin123")
        print()
        print("⚠️  Remember to change the admin password!")
        
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
