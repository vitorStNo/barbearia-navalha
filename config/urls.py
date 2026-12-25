"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.templatetags.static import static
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    # Alguns navegadores e robôs pedem /favicon.ico direto, sem ler o <head>
    path('favicon.ico', RedirectView.as_view(url=static('agenda/img/favicon.ico'))),
    path('', include('agenda.urls')),
]

# Páginas de erro: o Django procura sozinho os templates 404.html e 500.html
# (ficam em agenda/templates/). Só aparecem com DEBUG desligado; no DEBUG,
# aparece a página amarela de erro do Django, com os detalhes.
