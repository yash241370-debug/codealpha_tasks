from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib.auth.models import User
from .models import Task, Project, Comment
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.db.models import Q

@login_required(login_url='/login/')
def project_board(request):
    # 1. Pehle user ke projects nikal lo
    my_projects = (request.user.joined_projects.all() | request.user.created_projects.all()).distinct()
    
    # 2. 🔥 UPDATED: Ab tasks wo dikhenge jo ya toh aapko assign hain, YA aapke project mein hain
    my_tasks = Task.objects.filter(
        Q(assigned_to=request.user) | Q(project__in=my_projects)
    ).distinct()
    
    all_users = User.objects.exclude(id=request.user.id) # Task assign karne ke liye baki users

    if request.method == 'POST':
        # Naya Project Banane ka logic
        if 'create_project' in request.POST:
            project_name = request.POST.get('project_name')
            new_proj = Project.objects.create(name=project_name, created_by=request.user)
            new_proj.members.add(request.user)
            return redirect('board')
            
        # Naya Task Banane ka logic
        elif 'create_task' in request.POST:
            title = request.POST.get('title')
            project_id = request.POST.get('project_id')
            assignee_id = request.POST.get('assignee_id')
            priority = request.POST.get('priority')
            
            project = Project.objects.get(id=project_id)
            assignee = User.objects.get(id=assignee_id) if assignee_id else request.user
            
            task = Task.objects.create(
                title=title, project=project, assigned_to=assignee, priority=priority
            )
            
            # 🔥 Real-time notification trigger karna
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'global_notifications',
                {
                    'type': 'send_notification',
                    'message': f"🚀 New Task '{task.title}' was just assigned to {assignee.username}!"
                }
            )

            return redirect('board')

    context = {
        'todo_tasks': my_tasks.filter(status='TODO'),
        'in_progress_tasks': my_tasks.filter(status='IN_PROGRESS'),
        'done_tasks': my_tasks.filter(status='DONE'),
        'projects': my_projects,
        'users': all_users,
    }
    return render(request, 'AlphaBoard/board.html', context)

@login_required
def update_task_status(request, task_id, new_status):
    # 🔥 UPDATED: 'assigned_to' hata diya, ab creator bhi status change kar payega
    task = get_object_or_404(Task, id=task_id)
    task.status = new_status
    task.save()
    return redirect('board')

# 🔥 Task ke andar Comments karne ka logic
@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    comments = task.comments.all().order_by('-created_at')

    if request.method == 'POST':
        content = request.POST.get('comment_content')
        if content:
            Comment.objects.create(task=task, user=request.user, content=content)
            return redirect('task_detail', task_id=task.id)

    return render(request, 'AlphaBoard/task_detail.html', {'task': task, 'comments': comments})

def custom_logout(request):
    logout(request)
    return redirect('/login/')

def register(request):
    # Agar user pehle se login hai, toh wapas board par bhej do
    if request.user.is_authenticated:
        return redirect('board')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user) # Register hote hi automatic login ho jayega
            return redirect('board')
    else:
        form = UserCreationForm()
    
    return render(request, 'AlphaBoard/register.html', {'form': form})

# 🔥 History Page ka logic
@login_required
def task_history(request):
    # Sirf wo tasks jo DONE ho chuke hain aur is user ko assigned the
    completed_tasks = Task.objects.filter(status='DONE', assigned_to=request.user).order_by('-created_at')
    
    # Wo saare projects jisme user member hai ya usne banaya hai
    my_projects = (request.user.joined_projects.all() | request.user.created_projects.all()).distinct().order_by('-created_at')

    context = {
        'completed_tasks': completed_tasks,
        'projects': my_projects,
    }
    return render(request, 'AlphaBoard/history.html', context)

# 🔥 NAYA: Comment Delete karne ka logic
@login_required
def delete_comment(request, comment_id):
    # Sirf wahi user delete kar sakta hai jisne comment kiya ho
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    task_id = comment.task.id
    comment.delete()
    return redirect('task_detail', task_id=task_id)

# 🔥 NAYA: Profile aur Account Deletion ka logic
@login_required
def user_profile(request):
    if request.method == 'POST':
        # Agar profile update karne ka button dabaya
        if 'update_profile' in request.POST:
            request.user.first_name = request.POST.get('first_name', '')
            request.user.last_name = request.POST.get('last_name', '')
            request.user.email = request.POST.get('email', '')
            request.user.save()
            return redirect('profile')
            
        # Agar account delete karne ka button dabaya
        elif 'delete_account' in request.POST:
            user = request.user
            logout(request) # Pehle bahar nikalo
            user.delete()   # Phir account uda do
            return redirect('login')

    return render(request, 'AlphaBoard/profile.html')