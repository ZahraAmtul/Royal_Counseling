"""
Client change request (Dec 2026): remove all existing articles so the blog can be
rebuilt from scratch. Likes and comments on those articles are removed with them.
Categories and tags are kept. New articles can be added in Admin > Blog > Posts.
"""
from django.db import migrations


def forwards(apps, schema_editor):
    Post = apps.get_model('blog', 'Post')
    for post in Post.objects.all():
        if post.featured_image:
            post.featured_image.delete(save=False)   # remove the uploaded image file too
        post.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('blog', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
