from django.views.generic import ListView, CreateView, UpdateView, View
from .models import Tasks
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect, get_object_or_404
from .forms import TodoForm


# Create your views here.
class IndexView(LoginRequiredMixin, ListView):
    """
    Displays a list of todo tasks belonging to the current user.

    Only authenticated users can access this view.
    """

    template_name = "todo/index.html"
    context_object_name = "tasks"

    def get_queryset(self):
        """
        Returns only the todo items created by the logged-in user.
        """

        return Tasks.objects.filter(user=self.request.user).order_by("-created_date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["completed_count"] = sum(1 for task in context["tasks"] if task.completed)
        context["open_count"] = len(context["tasks"]) - context["completed_count"]
        return context


class TodoCreateView(LoginRequiredMixin, CreateView):
    """
    Handles creating a new todo task.

    The newly created todo item is automatically assigned
    to the currently authenticated user.
    """

    model = Tasks
    form_class = TodoForm
    success_url = reverse_lazy("todo:index")

    def form_valid(self, form):
        """
        Assigns the current user before saving the todo object.
        """

        form.instance.user = self.request.user
        return super().form_valid(form)


class TodoEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    Handles updating an existing todo task.

    Users can only edit their own todo items.
    """

    model = Tasks
    form_class = TodoForm
    template_name = "todo/update.html"
    success_url = reverse_lazy("todo:index")

    def test_func(self):
        """
        Shoe the 403 to user ask a task that wasnt for it
        """
        todo = self.get_object()
        return todo.user == self.request.user


class TodoComplete(LoginRequiredMixin, View):
    """
    Marks a todo task as completed.

    This view updates the completion status of a selected todo item.
    """

    model = Tasks
    success_url = reverse_lazy("todo:index")

    def post(self, request, *args, **kwargs):
        """
        Marks one of the current user's tasks as completed.
        """

        task = get_object_or_404(Tasks, id=kwargs.get("pk"), user=request.user)
        task.completed = True
        task.save(update_fields=["completed", "updated_date"])
        return redirect(self.success_url)


class TodoNotComplete(LoginRequiredMixin, View):
    """
    Marks a todo task as NOt completed.

    This view updates the completion status of a selected todo item.
    """

    model = Tasks
    success_url = reverse_lazy("todo:index")

    def post(self, request, *args, **kwargs):
        """
        Reopens one of the current user's completed tasks.
        """

        task = get_object_or_404(Tasks, id=kwargs.get("pk"), user=request.user)
        task.completed = False
        task.save(update_fields=["completed", "updated_date"])
        return redirect(self.success_url)


class TodoDeleteView(LoginRequiredMixin, View):
    """
    Deletes a todo task owned by the current user.

    The deletion is handled through a POST request to prevent
    accidental removals.
    """

    def post(self, request, *args, **kwargs):
        """
        Deletes the selected todo item and redirects back to the index page.
        """

        todo = get_object_or_404(
            Tasks, pk=kwargs.get("pk"), user=request.user
        )

        todo.delete()

        return redirect(reverse_lazy("todo:index"))
