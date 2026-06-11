# AlphaSocial/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.core.mail import EmailMultiAlternatives, send_mail
from django.conf import settings
from django.db.models import Q  
from .models import Post, Comment, Follow, Profile, SocialOTP, Notification
import random

# ==========================================
# 0. CORE UTILITY ENGINES & HELPERS
# ==========================================

def send_professional_html_email(subject, to_email, text_content, html_content):
    """
    Spam protection aur clean address limits ke sath templates dispatch karne ka helper function.
    """
    from_display_name = f"AlphaSocial Network <{settings.EMAIL_HOST_USER}>"
    msg = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=from_display_name,
        to=[to_email],
        headers={'X-Priority': '1', 'X-MSMail-Priority': 'High', 'Importance': 'High'}
    )
    msg.attach_alternative(html_content, "text/html")
    msg.send(fail_silently=True)


# ==========================================
# 1. GATEWAY & IDENTITY REGISTRATION HUB (OTP)
# ==========================================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('social_feed')
    if request.method == 'POST':
        uname = request.POST.get('username', '').strip()
        pword = request.POST.get('password')
        u_email = request.POST.get('email', '').strip()
        
        if User.objects.filter(username=uname).exists():
            return render(request, 'AlphaSocial/register.html', {'error': 'Username already taken!'})
        if User.objects.filter(email=u_email).exists():
            return render(request, 'AlphaSocial/register.html', {'error': 'Email already registered!'})
        
        request.session['pending_user'] = {'username': uname, 'password': pword, 'email': u_email}
        
        otp_code = str(random.randint(100000, 999999))
        SocialOTP.objects.create(email=u_email, code=otp_code)
        
        subject = f"Verify Your Identity - Activation Code: {otp_code}"
        text_body = f"Hello {uname},\n\nYour security verification code is: {otp_code}"
        html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 500px; margin: 0 auto; border: 1px solid #e0e0e0; border-radius: 8px; padding: 25px; color: #333;">
            <h2 style="color: #0d6efd; text-align: center; margin-bottom: 20px;">#AlphaSocial Security</h2>
            <p>Dear <strong>{uname}</strong>,</p>
            <p>Please verify your email identity using the secure authorization passcode below:</p>
            <div style="background-color: #f8f9fa; border: 1px dashed #0d6efd; font-size: 28px; font-weight: bold; letter-spacing: 4px; text-align: center; padding: 15px; margin: 25px 0; color: #212529; border-radius: 6px;">{otp_code}</div>
        </div>
        """
        send_professional_html_email(subject, u_email, text_body, html_body)
        return redirect('verify_social_otp')
    return render(request, 'AlphaSocial/register.html')


def verify_social_otp(request):
    pending_data = request.session.get('pending_user')
    if not pending_data: 
        return redirect('register')
        
    if request.method == 'POST':
        user_otp = request.POST.get('otp', '').strip()
        email = pending_data['email']
        username = pending_data['username']
        
        otp_entry = SocialOTP.objects.filter(email=email, code=user_otp).last()
        if otp_entry:
            user = User.objects.create_user(username=username, password=pending_data['password'], email=email)
            Profile.objects.create(user=user)
            
            welcome_subject = f"Welcome aboard, {username}! Your AlphaSocial profile is live 🚀"
            welcome_text = f"Hi {username},\n\nWelcome to AlphaSocial Network!"
            welcome_html = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; border: 1px solid #dee2e6; border-radius: 12px; overflow: hidden;">
                <div style="background: linear-gradient(135deg, #0d6efd 0%, #0a58ca 100%); padding: 25px; text-align: center; color: white;">
                    <h1 style="margin: 0; font-size: 24px;">🎉 Welcome to #AlphaSocial</h1>
                </div>
                <div style="padding: 25px; line-height: 1.6;">
                    <p>Hi <strong>{username}</strong>,</p>
                    <p>Your official developer account has been securely activated into our timeline feed!</p>
                </div>
            </div>
            """
            send_professional_html_email(welcome_subject, email, welcome_text, welcome_html)
            
            auth_login(request, user)
            otp_entry.delete()
            del request.session['pending_user']
            return redirect('social_feed')
        else:
            return render(request, 'AlphaSocial/verify_otp.html', {'error': 'Invalid verification token entry!', 'email': email})
    return render(request, 'AlphaSocial/verify_otp.html', {'email': pending_data['email']})


# ==========================================
# 2. SESSION & ACCESS GATE CONTEXTS (LOGIN)
# ==========================================

def login_view(request):
    if request.user.is_authenticated: 
        return redirect('social_feed')
    if request.method == 'POST':
        uname = request.POST.get('username', '').strip()
        pword = request.POST.get('password')
        user = authenticate(username=uname, password=pword)
        if user is not None:
            auth_login(request, user)
            return redirect('social_feed')
        else:
            return render(request, 'AlphaSocial/login.html', {'error': 'Invalid Username or Password!'})
    return render(request, 'AlphaSocial/login.html')


def logout_view(request):
    auth_logout(request)
    return redirect('login')


# ==========================================
# 3. ACCOUNT SECURITY RECOVERY CONTROLLERS
# ==========================================

def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user_query = User.objects.filter(email=email)
        if not user_query.exists():
            return render(request, 'AlphaSocial/forgot_password.html', {'error': 'This email is not registered with us!'})
        
        user = user_query.first()
        otp_code = str(random.randint(100000, 999999))
        SocialOTP.objects.create(email=email, code=otp_code)
        
        request.session['reset_email'] = email
        subject = f"Reset Authorization Token Code: {otp_code}"
        text_body = f"Hello {user.username},\n\nYour reset code is: {otp_code}"
        html_body = f"<div style='font-family:Arial;padding:20px;'><h4>Security Request</h4><p>Your passcode is: <b>{otp_code}</b></p></div>"
        send_professional_html_email(subject, email, text_body, html_body)
        return redirect('reset_password_confirm')
    return render(request, 'AlphaSocial/forgot_password.html')


def reset_password_confirm_view(request):
    email = request.session.get('reset_email')
    if not email: 
        return redirect('login')
    if request.method == 'POST':
        otp = request.POST.get('otp', '').strip()
        new_password = request.POST.get('new_password')
        otp_entry = SocialOTP.objects.filter(email=email, code=otp).last()
        if otp_entry:
            user = User.objects.get(email=email)
            user.set_password(new_password)
            user.save()
            otp_entry.delete()
            del request.session['reset_email']
            return render(request, 'AlphaSocial/login.html', {'success': 'Password changed successfully! Please Sign In.'})
        else:
            return render(request, 'AlphaSocial/reset_confirm.html', {'error': 'Invalid reset token entry!'})
    return render(request, 'AlphaSocial/reset_confirm.html', {'email': email})


# ==========================================
# 4. LIVE SOCIAL STREAMING LAYERS (FEEDS)
# ==========================================

@login_required(login_url='login')
def social_feed(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        post_image = request.FILES.get('post_image')
        if content:
            new_post = Post.objects.create(user=request.user, content=content, post_image=post_image)
            
            # NOTIFICATION TRIGGER: Send alerts to all platform followers
            my_followers = Follow.objects.filter(user_to=request.user)
            for f in my_followers:
                Notification.objects.create(
                    sender=request.user, receiver=f.user_from, notification_type='post', post=new_post
                )
        return redirect('social_feed')

    # Universal Query Engine Parser
    query = request.GET.get('search_query', '').strip()
    if query:
        search_results = User.objects.filter(
            Q(username__icontains=query) | Q(social_profile__full_name__icontains=query)
        ).distinct().exclude(id=request.user.id)
    else:
        search_results = None

    posts = Post.objects.all().order_by('-created_at')
    suggested_users = User.objects.exclude(id=request.user.id)[:5]
    following_ids = Follow.objects.filter(user_from=request.user).values_list('user_to_id', flat=True)

    # 🔥 FIXED NOTIFICATION FETCHER SYSTEM: Slicing slice bug fixed here
    all_notifications = Notification.objects.filter(receiver=request.user)
    unread_count = all_notifications.filter(is_read=False).count()
    notifications = all_notifications.order_by('-created_at')[:10]
    
    # Mark as read cleanly after generation
    all_notifications.filter(is_read=False).update(is_read=True)

    return render(request, 'AlphaSocial/feed.html', {
        'posts': posts, 'suggested_users': suggested_users, 'following_ids': following_ids,
        'search_results': search_results, 'query': query, 'notifications': notifications, 'unread_count': unread_count
    })


# ==========================================
# 5. USER CONNECTIONS & NETWORKING CONTROL
# ==========================================

@login_required(login_url='login')
def toggle_follow(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if user_to_follow != request.user:
        follow_entry = Follow.objects.filter(user_from=request.user, user_to=user_to_follow)
        if follow_entry.exists():
            follow_entry.delete()
            Notification.objects.filter(sender=request.user, receiver=user_to_follow, notification_type='follow').delete()
        else:
            try:
                Follow.objects.create(user_from=request.user, user_to=user_to_follow)
                Notification.objects.create(sender=request.user, receiver=user_to_follow, notification_type='follow')
            except IntegrityError:
                pass
    return redirect(request.META.get('HTTP_REFERER', 'social_feed'))


@login_required(login_url='login')
def like_post(request, pk):
    """
    Handles dynamic post like/unlike toggles.
    """
    post = get_object_or_404(Post, pk=pk)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect(request.META.get('HTTP_REFERER', 'social_feed'))


@login_required(login_url='login')
def add_comment(request, pk):
    if request.method == 'POST':
        post = get_object_or_404(Post, pk=pk)
        comment_text = request.POST.get('comment_text', '').strip()
        if comment_text: 
            Comment.objects.create(post=post, user=request.user, content=comment_text)
    return redirect(request.META.get('HTTP_REFERER', 'social_feed'))


# ==========================================
# 6. SYSTEM CUSTOM VISUAL DASHBOARDS (PROFILES)
# ==========================================

@login_required(login_url='login')
def user_profile(request, username):
    target_user = get_object_or_404(User, username=username)
    target_profile, created = Profile.objects.get_or_create(user=target_user)
    followers_count = Follow.objects.filter(user_to=target_user).count()
    following_count = Follow.objects.filter(user_from=target_user).count()
    is_following = Follow.objects.filter(user_from=request.user, user_to=target_user).exists()
    
    can_view_content = True
    if target_profile.is_private and not is_following and request.user != target_user:
        can_view_content = False
        
    user_posts = target_user.posts.all().order_by('-created_at') if can_view_content else []

    if request.method == 'POST' and request.user == target_user:
        new_name = request.POST.get('full_name')
        new_bio = request.POST.get('bio')
        new_pic = request.FILES.get('profile_pic')
        privacy_status = request.POST.get('is_private') == 'on' 
        
        if new_name is not None: target_profile.full_name = new_name.strip()
        if new_bio is not None: target_profile.bio = new_bio.strip()
        if new_pic: target_profile.profile_pic = new_pic
        target_profile.is_private = privacy_status
        target_profile.save()
        return redirect('user_profile', username=username)
        
    return render(request, 'AlphaSocial/profile.html', {
        'target_user': target_user, 'target_profile': target_profile, 'user_posts': user_posts,
        'followers_count': followers_count, 'following_count': following_count, 'is_following': is_following, 'can_view_content': can_view_content
    })


# ==========================================
# 7. HIGH SECURITY CRITICAL UTILITIES & METRICS
# ==========================================

@login_required(login_url='login')
def admin_dashboard_view(request):
    if not request.user.is_superuser: 
        return redirect('social_feed')
    total_users = User.objects.count()
    total_posts = Post.objects.count()
    total_comments = Comment.objects.count()
    total_followers = Follow.objects.count()
    pending_otps = SocialOTP.objects.count()
    all_posts = Post.objects.all()
    post_labels = [f"Post #{p.id} ({p.user.username})" for p in all_posts[:7]]
    post_likes = [p.total_likes() for p in all_posts[:7]]
    post_comments = [p.comments.count() for p in all_posts[:7]]
    return render(request, 'AlphaSocial/admin_dashboard.html', {
        'total_users': total_users, 'total_posts': total_posts, 'total_comments': total_comments,
        'total_followers': total_followers, 'pending_otps': pending_otps, 'post_labels': post_labels, 'post_likes': post_likes, 'post_comments': post_comments
    })


@login_required(login_url='login')
def delete_account_view(request):
    if request.user.is_superuser: 
        return redirect('social_feed')
    if request.method == 'POST':
        user = request.user
        auth_logout(request)
        user.delete()
        return redirect('register')
    return redirect('social_feed')