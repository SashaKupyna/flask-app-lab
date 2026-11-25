from datetime import datetime
from flask import flash, redirect, render_template, request, session, url_for
from app import db
from app.models import User
from . import post_bp
from .forms import PostForm
from .models import Post, Tag


@post_bp.route("", strict_slashes=False)
@post_bp.route("/", strict_slashes=False)
def all_posts():
    stmt = (
        db.select(Post)
        .where(Post.is_active.is_(True))
        .order_by(Post.posted.desc())
    )
    posts = db.session.scalars(stmt).all()
    return render_template("posts.html", posts=posts, title="Всі пости")


@post_bp.route("/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()
    if form.validate_on_submit():
        user_id = form.author_id.data if form.author_id.data else None
        if not user_id and session.get("user"):
            user = db.session.scalar(
                db.select(User).where(User.username == session.get("user"))
            )
            if user:
                user_id = user.id

        selected_tags = []
        if form.tags.data:
            selected_tags = db.session.scalars(
                db.select(Tag).where(Tag.id.in_(form.tags.data))
            ).all()

        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data or datetime.now(),
            category=form.category.data,
            user_id=user_id,
            tags=list(selected_tags),
        )
        db.session.add(new_post)
        db.session.commit()
        flash(f"Пост '{new_post.title}' успішно додано!", "success")
        return redirect(url_for(".all_posts"))
    elif request.method == "POST":
        flash("Помилка валідації форми. Перевірте введені дані.", "danger")

    return render_template(
        "add_post.html",
        form=form,
        title="Створити пост",
        is_edit=False,
    )


@post_bp.route("/<int:id>")
def detail_post(id):
    post = db.get_or_404(Post, id)
    return render_template("detail_post.html", post=post, title=post.title)


@post_bp.route("/<int:id>/update", methods=["GET", "POST"])
def update_post(id):
    post = db.get_or_404(Post, id)
    form = PostForm(obj=post)

    if request.method == "GET":
        form.publish_date.data = post.posted
        form.author_id.data = post.user_id
        form.tags.data = [t.id for t in post.tags]

    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.is_active = form.is_active.data
        post.category = form.category.data
        if form.publish_date.data:
            post.posted = form.publish_date.data
        if form.author_id.data:
            post.user_id = form.author_id.data
        if form.tags.data is not None:
            post.tags = list(
                db.session.scalars(
                    db.select(Tag).where(Tag.id.in_(form.tags.data))
                ).all()
            )
        db.session.commit()
        flash(f"Пост '{post.title}' успішно оновлено!", "success")
        return redirect(url_for(".detail_post", id=post.id))
    elif request.method == "POST":
        flash("Помилка при оновленні поста. Перевірте введені дані.", "danger")

    return render_template(
        "add_post.html",
        form=form,
        post=post,
        title=f"Редагувати: {post.title}",
        is_edit=True,
    )


@post_bp.route("/<int:id>/delete", methods=["GET", "POST"])
def delete_post(id):
    post = db.get_or_404(Post, id)
    if request.method == "POST":
        title = post.title
        db.session.delete(post)
        db.session.commit()
        flash(f"Пост '{title}' успішно видалено!", "info")
        return redirect(url_for(".all_posts"))

    return render_template(
        "delete_confirm.html",
        post=post,
        title=f"Видалити: {post.title}",
    )
