"""Publish blog posts kept in the repo (content_posts/*.json) on deploy.

Usage:
    python manage.py sync_posts              # create posts whose slug is not in the database yet
    python manage.py sync_posts --dry-run

Create-only: a post that already exists (added earlier by this command or in the admin) is
never changed, so edits made in the admin are kept. The image named in each JSON file is copied
from content_posts/images/ into MEDIA_ROOT if it is not there yet. Nothing is ever deleted.
"""
import glob
import json
import os
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.text import slugify

from das_app.models import BlogCategory, Blogs

DEFAULT_DIR = os.path.join(settings.BASE_DIR, 'content_posts')


class Command(BaseCommand):
    help = 'Create blog posts from content_posts/*.json that are not in the database yet.'

    def add_arguments(self, parser):
        parser.add_argument('--path', default=DEFAULT_DIR)
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **opts):
        folder, dry = opts['path'], opts['dry_run']
        files = sorted(glob.glob(os.path.join(folder, '*.json')))
        created = skipped = 0
        for path in files:
            try:
                with open(path, encoding='utf-8') as fh:
                    post = json.load(fh)
                slug = post['slug']
            except (OSError, ValueError, KeyError) as exc:
                self.stderr.write('  ! skipped %s: %s' % (os.path.basename(path), exc))
                continue
            if Blogs.objects.filter(slug=slug).exists():
                skipped += 1
                continue
            if not dry:
                self._copy_image(folder, post.get('image', ''))
                with transaction.atomic():
                    self._create(post)
            created += 1
            self.stdout.write('  + %s' % slug)
        self.stdout.write(self.style.SUCCESS('%sBlog posts: %d created, %d already present' % (
            '[dry-run] ' if dry else '', created, skipped)))

    @staticmethod
    def _copy_image(folder, rel):
        if not rel:
            return
        src = os.path.join(folder, 'images', rel)
        dest = os.path.join(settings.MEDIA_ROOT, rel)
        if os.path.exists(src) and not os.path.exists(dest):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(src, dest)

    @staticmethod
    def _create(post):
        category = None
        name = (post.get('category') or '').strip()[:100]
        if name:
            category = BlogCategory.objects.filter(name__iexact=name).first()
            if category is None:
                category = BlogCategory.objects.create(name=name, slug=slugify(name)[:50] or 'general')
        added = parse_datetime(post.get('added_date') or '') or timezone.now()
        if timezone.is_naive(added):
            added = timezone.make_aware(added)
        blog = Blogs(
            slug=post['slug'],
            title=post['title'][:255],
            category=category,
            content=post.get('content', ''),
            excerpt=(post.get('excerpt') or '')[:300],
            tags=(post.get('tags') or '')[:255],
            is_published=bool(post.get('is_published', True)),
            featured=bool(post.get('featured', False)),
            read_time=int(post.get('read_time') or 5),
            added_date=added,
            meta_title=(post.get('meta_title') or '')[:60],
            meta_description=(post.get('meta_description') or '')[:160],
            meta_keywords=(post.get('meta_keywords') or '')[:255],
        )
        blog.image.name = post.get('image', '')
        blog.save()
