from django.db import models

class Project(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Translation(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="translations", 
        null=True,
        blank=True 
    )  
     
    source_lang = models.CharField(max_length=10)   
    target_lang = models.CharField(max_length=10)   
    source_text = models.TextField()               
    translated_text = models.TextField()           
    created_at = models.DateTimeField(auto_now_add=True)  

    def __str__(self):
        return f"{self.source_text} ({self.source_lang} → {self.target_lang})"

class Language(models.Model):
    code = models.CharField(max_length=10, unique=True)  # 'tr', 'en'
    name = models.CharField(max_length=50)
    is_source = models.BooleanField(default=False)

    def __str__(self):
        return self.name
