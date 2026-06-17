import os

apps = ['core', 'payroll', 'announcements']
for name in apps:
    os.makedirs(f'apps/{name}/migrations', exist_ok=True)
    open(f'apps/{name}/__init__.py', 'w').close()
    open(f'apps/{name}/admin.py', 'w').close()
    open(f'apps/{name}/models.py', 'w').close()
    open(f'apps/{name}/views.py', 'w').close()
    open(f'apps/{name}/urls.py', 'w').close()
    open(f'apps/{name}/migrations/__init__.py', 'w').close()
    open(f'apps/{name}/apps.py', 'w').write(f'from django.apps import AppConfig\nclass {name.capitalize()}Config(AppConfig):\n    default_auto_field = "django.db.models.BigAutoField"\n    name = "apps.{name}"\n')
