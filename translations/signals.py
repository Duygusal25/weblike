from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Translation, Language  # Language modelin varsa buradan alacağız

@receiver(post_save, sender=Translation)
def create_missing_translations(sender, instance, created, **kwargs):
    if not created:
        return

    project = instance.project
    source_lang = instance.source_lang
    source_text = instance.source_text

    # Burada dilleri dinamik çekiyoruz:
    target_languages = Language.objects.values_list('code', flat=True)

    for lang in target_languages:
        if lang == source_lang:
            continue  # Kaynak dili atla

        Translation.objects.get_or_create(
            project=project,
            source_lang=source_lang,  # hep kaynak dildeki metni referans alıyoruz
            target_lang=lang,
            source_text=source_text,
            defaults={'translated_text': ''}
        )
