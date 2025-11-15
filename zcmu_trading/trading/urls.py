from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserRegistrationView, UserLoginView, CurrentUserView,
    ProductViewSet, CategoryViewSet,
    ProductPublicListView, ProductPublicDetailView,
    FrontendView,
    ConversationViewSet,
    MessageViewSet
)

# 创建路由器
router = DefaultRouter()

# 注册视图集
router.register(r'products', ProductViewSet, basename='product')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'conversations', ConversationViewSet, basename='conversation')
router.register(r'messages', MessageViewSet, basename='message')

# 定义API路由
urlpatterns = [
    # 前端视图路由
    path('', FrontendView.as_view(), name='frontend'),
    
    # 认证相关路由
    path('auth/register/', UserRegistrationView.as_view(), name='user-register'),
    path('auth/login/', UserLoginView.as_view(), name='user-login'),
    path('auth/me/', CurrentUserView.as_view(), name='current-user'),
    
    # 公开的商品路由（不需要认证）
    path('public/products/', ProductPublicListView.as_view(), name='public-product-list'),
    path('public/products/<int:pk>/', ProductPublicDetailView.as_view(), name='public-product-detail'),
    
    # 注册路由器路由
    path('', include(router.urls)),
]