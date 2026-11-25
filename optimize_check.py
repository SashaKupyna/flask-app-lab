"""
Скрипт для виконання та перевірки пункту 13:
Оптимізація завантаження авторів і тегів дописів (N+1 проблема).
Кількість SELECT-запитів підраховується АВТОМАТИЧНО через події SQLAlchemy.
"""

import logging
from sqlalchemy import event, select
from sqlalchemy.orm import joinedload, selectinload
from app import create_app, db
from app.posts.models import Post

# Увімкнення логування SQL-запитів у консоль
logging.basicConfig()
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

app = create_app("development")

# Список для автоматичного перехоплення та підрахунку SELECT-запитів
captured_queries = []


def on_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    cleaned = statement.strip().upper()
    if cleaned.startswith("SELECT"):
        captured_queries.append(statement)


with app.app_context():
    # Підключаємо лічильник до двигуна бази даних
    event.listen(db.engine, "before_cursor_execute", on_before_cursor_execute)

    # ==========================================
    # 1. ВАРІАНТ БЕЗ .options() (Lazy Loading)
    # ==========================================
    print("\n" + "=" * 60)
    print("1. ВАРІАНТ БЕЗ .options() (Lazy Loading)")
    print("=" * 60)

    db.session.remove()
    captured_queries.clear()

    stmt1 = select(Post).order_by(Post.id.desc())
    posts1 = db.session.scalars(stmt1).all()
    count_posts1 = len(posts1)
    for post in posts1:
        print(f"--> {post.title} | {post.user.username if post.user else 'No user'} | {[t.name for t in post.tags]}")

    select_count_lazy = len(captured_queries)

    # ==========================================
    # 2. ВАРІАНТ ІЗ joinedload() ТА selectinload()
    # ==========================================
    print("\n" + "=" * 60)
    print("2. ВАРІАНТ ІЗ joinedload() ТА selectinload() (Eager Loading)")
    print("=" * 60)

    db.session.remove()  # Очищення сесії для чистоти експерименту
    captured_queries.clear()

    stmt2 = (
        select(Post)
        .options(
            joinedload(Post.user),
            selectinload(Post.tags),
        )
        .order_by(Post.id.desc())
    )
    posts2 = db.session.scalars(stmt2).all()
    count_posts2 = len(posts2)
    for post in posts2:
        print(f"--> {post.title} | {post.user.username if post.user else 'No user'} | {[t.name for t in post.tags]}")

    select_count_eager = len(captured_queries)

    # ==========================================
    # 3. АВТОМАТИЧНО СФОРМОВАНА ТАБЛИЦЯ
    # ==========================================
    print("\n" + "=" * 70)
    print("ТАБЛИЦЯ ПОРІВНЯННЯ (АВТОМАТИЧНО ПІДРАХОВАНО):")
    print(f"{'Варіант запиту':<40} | {'Кількість дописів':<17} | {'Кількість SELECT'}")
    print("-" * 75)
    print(f"{'Без .options() (Lazy)':<40} | {count_posts1:<17} | {select_count_lazy}")
    print(f"{'Із joinedload() та selectinload() (Eager)':<40} | {count_posts2:<17} | {select_count_eager}")
    print("=" * 70 + "\n")
