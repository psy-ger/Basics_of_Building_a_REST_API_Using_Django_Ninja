"""
URL configuration for basics_of_building_a_rest_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path
from ninja import NinjaAPI
from tasks import api as tasks_api
from shop import api as shop_api
from movies import api as movies_api
from blog import api as blog_api
from monitoring import api as monitoring_api
from library import api as library_api
from education import api as education_api

api = NinjaAPI(title='Task Manager API')
api.add_router('/v1/', tasks_api.router)
api.add_router('/v1/', shop_api.router)
api.add_router('/v1/', movies_api.router)
api.add_router('/v1/', blog_api.router)
api.add_router('/v1/', monitoring_api.router)
api.add_router('/v1/', library_api.router)
api.add_router('/v1/', education_api.router)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', api.urls),
]
