"""
URL configuration for zcmu_trading project.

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
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from trading.views import FrontendView

# 先配置常规URL和媒体文件URL，确保它们在前端路由之前被捕获
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('trading.urls')),
]

# 添加媒体文件URL配置
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# 最后添加前端路由捕获，确保它不会拦截媒体文件请求
urlpatterns += [
    # 前端页面路由，匹配所有未被其他路由匹配的路径
    path('', FrontendView.as_view(), name='frontend'),
    path('<path:path>', FrontendView.as_view(), name='frontend-path'),
]
