from django.db import models

# Create your models here.
def avatar_upload_path(instance, filename):
    return f"avatars/user_{instance.id}/{filename}"


class User(models.Model):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    dob = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_path, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.email
    
class Game(models.Model):
    GENRE_CHOICES = [
        ("Action", "Action"),
        ("Adventure", "Adventure"),
        ("Strategy", "Strategy"),
        ("RPG", "RPG"),
        ("Arcade", "Arcade"),
        ("Tactical shooter", "Tactical shooter"),
        ("Other", "Other"),
    ]
    
    game_name = models.CharField(max_length=200)
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES)
    release_date = models.DateField()
    description = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="games")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return self.game_name
    
class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="ratings")
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="ratings" )
    rate = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ("user", "game")
        ordering = ["-rate", "-created_at"]
        
    def __str__(self):
        return f"{self.user.email} {self.game.game_name} ({self.rate})"
    
    
