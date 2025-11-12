from django.shortcuts import render, redirect, get_object_or_404
from game_app.models import User, Game, Rating
from django.db.models import Avg
from datetime import date
import bcrypt
import re
from django.contrib import messages

# Create your views here.
NAME_RE = re.compile(r"^[A-Za-z]+$")
EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
PASSWORD_RE = re.compile(r"^(?=.*\d).{8,}$")

def current_user(request):
    user_id = request.session.get("user_id")
    return User.objects.filter(id=user_id).first()

def regitser(request):
    if request.method == "POST":
        errors = {}
        
        first_name = request.POST["first_name"].strip()
        last_name = request.POST["last_name"].strip()
        email = request.POST["email"].strip().lower()
        dob = request.POST["dob"]
        password =request.POST["password"]
        confirm = request.POST["confirm_password"]
        avatar = request.FILES.get("avatar")
        
        if not NAME_RE.match(first_name):
            errors["first_name"] = "First name must contain letters only"
            
        if not NAME_RE.match(last_name):
            errors["last_name"] = "Last name must contain letters only"
            
        if not EMAIL_RE.match(email):
            errors["email"] = "invalid email"
        
        if User.objects.filter(email=email).exists():
            errors["email"] = "email exist"
        
        if not PASSWORD_RE.match(password):
            errors["password"] = "password must be at least 8 CHAR"  
            
        if password != confirm:
            errors["confirm"] = "password not match"  
            
        if dob:
            dob_date = date.fromisoformat(dob)
            age = date.today().year - dob_date.year - ((date.today().month, date.today().day) < (dob_date.month, dob_date.day))
            if age < 18:
                errors["dob"] = "at least 18 years old"
        
        if errors:
            return render(request, "auth.html", {"errors": errors})
        
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        
        User.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=hashed,
            dob=dob,
            avatar=avatar,
        )
        return redirect('dashboard')
    return render(request, "auth.html")

def login_view(request):
    if request.method == "POST":
        email = request.POST['email'].strip().lower()
        password = request.POST["password"].encode()
            
        try:
            user = User.objects.get(email=email)
            if bcrypt.checkpw(password, user.password.encode()):
                request.session["user_id"] = user.id
                return redirect('dashboard')
        except User.DoesNotExist:
            pass
        
        return render(request, "auth.html", {"login_error": "Invalid credentials"})
    return render(request, "auth.html")

def logout(request):
    request.session.flush()
    return redirect('login')

def dashboard(request):
    user = current_user(request)
    if not user:
        return redirect('auth')
    
    query = request.GET.get("query", "").strip()
    
    games = Game.objects.all()
    if query:
        games = games.filter(game_name__icontains=query)
        
    games = games.annotate(avg_rate=Avg("ratings__rate")).order_by("-created_at")
    return render(request, "dashboard.html", {"user": user, "games": games})

def create_game(request):
    user = current_user(request)
    if not user:
        return redirect('auth')
    
    if request.method == "POST":
        errors ={}
        
        name = request.POST.get("game_name", "").strip()
        genre = request.POST.get("genre")
        release = request.POST.get("release_date")
        description = request.POST.get("description").strip()
        
        if len(name)< 2:
            errors["game_name"] = "game name must be at least 2 CHAR"
            
        if not description:
            errors["description"] = "plaese add description"
            
        if release:
            try:
                release_date = date.fromisoformat(release)
                if release_date > date.today():
                    errors["release_date"] = "release date cannot be in future"
                    
            except:
                errors["release_date"] = "invalid format"
                
        if errors:
            return render(request, "edit_game.html", {"errors" : errors, "action": "Create", "user":user})
            
        Game.objects.create(
            game_name=name,
            genre=genre,
            release_date=release_date,
            description=description,
            created_by=user,
        )
        return redirect('dashboard')
    return render(request, "edit_game.html", {"action":"Create", "user":user})
    
    
def edit_game(request, pk):
    user = current_user(request)
    if not user:
        return redirect('auth')
    
    game = get_object_or_404(Game, id=pk, created_by=user)
    
    if request.method == "POST":
        errors ={}
        
        name = request.POST.get("game_name", "").strip()
        genre = request.POST.get("genre")
        release = request.POST.get("release_date")
        description = request.POST.get("description").strip()
        
        if len(name)< 2:
            errors["game_name"] = "game name must be at least 2 CHAR"
            
        if not description:
            errors["description"] = "plaese add description"
            
        if release:
            try:
                release_date = date.fromisoformat(release)
                if release_date > date.today():
                    errors["release_date"] = "release date cannot be in future"
                    
            except:
                errors["release_date"] = "invalid format"
                
        if errors:
            return render(request, "edit_game.html", {"errors" : errors, "action": "Edit", "user":user})
            
        
            game.game_name=name,
            game.genre=genre,
            game.release_date=release_date,
            game.description=description,
            game.save()
        
        return redirect('game_detail', pk=pk)
    return render(request, "edit_game.html", {"action":"Edit", "user":user, "game":game})

def delete_game(request,pk):
    user = current_user(request)
    if not user:
        return redirect('auth')
    
    game = get_object_or_404(Game, id=pk, created_by=user)
    game.delete()
    
    return redirect('dashboard')

def game_detail(request, pk):
    user = current_user(request)
    game = get_object_or_404(Game, id=pk)
    players = game.ratings.select_related("user").order_by("-rate", "-created_at")
    
    if request.method == "POST":
        if not user:
            return redirect('auth')
        
        try:
            rate = int(request.POST.get("rate"))
        except:
            rate = 0
    
        if rate < 1 or rate > 5:
            messages.error(request, "Rate must be bettwen 1 and 5")
            return redirect('game_detail', pk=pk)
    
        Rating.objects.update_or_create(user=user, game=game, defaults={"rate":rate})
    
        return redirect('game_detail', pk=pk)

    avg_rate = game.ratings.aggregate(avg=Avg("rate"))["avg"]

    return render(request, 'game_detail.html', {"game":game,"user":user,"players":players,"avg_rate":avg_rate})
