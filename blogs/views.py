from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def home(request):
    posts = BlogPost.objects.select_related("owner").order_by("date_added")
    return render(request, "blogs/home.html", {"posts": posts})


@login_required
def new_post(request):
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "Your post was published.")
            return redirect("blogs:home")
    else:
        form = BlogPostForm()
    return render(request, "blogs/new_post.html", {"form": form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)

    if post.owner != request.user:
        raise Http404

    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Your post was updated.")
            return redirect("blogs:home")
    else:
        form = BlogPostForm(instance=post)

    return render(
        request,
        "blogs/edit_post.html",
        {"post": post, "form": form},
    )