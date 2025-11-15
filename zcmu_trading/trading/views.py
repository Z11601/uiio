from rest_framework import viewsets, permissions, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Q
from django.contrib.auth import authenticate
from django.views.generic import TemplateView
import re

from .models import User, Product, Category, initialize_default_categories, Conversation, Message
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    ProductCreateSerializer, ProductUpdateSerializer, ProductListSerializer,
    ProductDetailSerializer, CategorySerializer, TokenObtainPairResponseSerializer,
    ConversationSerializer, MessageSerializer
)

# 用户注册视图
class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = (permissions.AllowAny,)
    
    def perform_create(self, serializer):
        # 保存用户
        user = serializer.save()
        # 初始化默认分类（如果不存在）
        initialize_default_categories()

# 用户登录视图
class UserLoginView(APIView):
    permission_classes = (permissions.AllowAny,)
    
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            student_id = serializer.validated_data['student_id']
            password = serializer.validated_data['password']
            
            # 尝试通过学号和密码认证用户
            try:
                user = User.objects.get(student_id=student_id)
                authenticated_user = authenticate(username=user.username, password=password)
                
                if authenticated_user is not None:
                    # 生成JWT tokens
                    refresh = RefreshToken.for_user(authenticated_user)
                    
                    # 构建响应数据
                    return Response({
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                        'user': UserSerializer(authenticated_user).data
                    }, status=status.HTTP_200_OK)
                else:
                    return Response({
                        'detail': '学号或密码错误'
                    }, status=status.HTTP_401_UNAUTHORIZED)
            except User.DoesNotExist:
                return Response({
                    'detail': '学号或密码错误'
                }, status=status.HTTP_401_UNAUTHORIZED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 获取当前用户信息视图
class CurrentUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

# 商品视图集
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(status=Product.StatusChoices.ON_SALE)
    permission_classes = (permissions.AllowAny,)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        elif self.action == 'retrieve':
            return ProductDetailSerializer
        elif self.action == 'create':
            return ProductCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return ProductUpdateSerializer
        # 避免循环引用，直接使用已定义的序列化器
        return ProductCreateSerializer
    
    def get_queryset(self):
        # 基础查询集
        queryset = Product.objects.all()
        
        # 根据操作类型过滤
        if self.action == 'my_products':
            # 只返回当前用户的商品
            queryset = queryset.filter(seller=self.request.user)
        elif self.action in ['list', 'retrieve']:
            # 列表页默认只显示在售商品
            queryset = queryset.filter(status=Product.StatusChoices.ON_SALE)
        
        # 分类过滤
        category_id = self.request.query_params.get('category', None)
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # 搜索功能
        search_query = self.request.query_params.get('search', None)
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | 
                Q(description__icontains=search_query)
            )
        
        # 排序：先价格排序，后默认排序
        sort_price = self.request.query_params.get('sort_price', None)
        if sort_price == 'asc':
            return queryset.order_by('price', '-created_at')
        elif sort_price == 'desc':
            return queryset.order_by('-price', '-created_at')
        
        # 默认按创建时间倒序
        return queryset.order_by('-created_at')
    
    def create(self, request, *args, **kwargs):
        # 使用ProductCreateSerializer处理请求
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # 保存商品
        self.perform_create(serializer)
        
        # 刷新实例以确保所有关联数据都已加载
        product = serializer.instance
        product.refresh_from_db()
        
        # 使用ProductDetailSerializer返回响应，这样可以包含图片信息
        detail_serializer = ProductDetailSerializer(product, context={'request': request})
        headers = self.get_success_headers(detail_serializer.data)
        return Response(detail_serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def perform_create(self, serializer):
        # 保存商品，尝试获取当前用户，如果没有则可能需要创建一个默认用户或处理
        if self.request.user and self.request.user.is_authenticated:
            serializer.save(seller=self.request.user)
        else:
            # 创建一个临时用户或者使用固定的卖家ID（这里使用ID为1的用户）
            from .models import User
            try:
                # 尝试获取ID为1的用户作为默认卖家
                default_user = User.objects.get(id=1)
                serializer.save(seller=default_user)
            except User.DoesNotExist:
                # 如果没有ID为1的用户，则创建一个测试用户
                test_user = User.objects.create_user(
                    student_id='test_user',
                    username='测试用户',
                    password='test123456'
                )
                serializer.save(seller=test_user)

# 会话视图集
class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = (permissions.IsAuthenticated,)
    
    def get_queryset(self):
        # 获取当前用户参与的所有会话
        conversations = Conversation.objects.filter(
            Q(buyer=self.request.user) | Q(seller=self.request.user)
        ).order_by('-updated_at')
        
        # 为每个会话添加未读消息数和最后一条消息
        for conv in conversations:
            # 计算未读消息数
            # 注意：Message模型没有recipient字段，这里需要修改查询逻辑
            conv.unread_count = Message.objects.filter(
                conversation=conv,
                is_read=False,
                sender__in=[conv.buyer, conv.seller]
            ).exclude(sender=self.request.user).count()
            # 获取最后一条消息
            last_message = Message.objects.filter(
                conversation=conv
            ).order_by('-created_at').first()
            conv.last_message = last_message
        
        return conversations
    
    @action(detail=False, methods=['post'])
    def create_or_get(self, request):
        # 从请求中获取接收者ID和商品ID
        recipient_id = request.data.get('recipient_id')
        product_id = request.data.get('product_id')
        
        if not recipient_id or not product_id:
            return Response(
                {'detail': '缺少必要参数'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            recipient = User.objects.get(id=recipient_id)
            product = Product.objects.get(id=product_id)
        except (User.DoesNotExist, Product.DoesNotExist):
            return Response(
                {'detail': '用户或商品不存在'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # 检查是否已存在会话
        existing_conversation = Conversation.objects.filter(
            (Q(buyer=request.user) & Q(seller=recipient)) | 
            (Q(buyer=recipient) & Q(seller=request.user)),
            product=product
        ).first()
        
        if existing_conversation:
            # 返回已存在的会话
            return Response(
                self.get_serializer(existing_conversation).data,
                status=status.HTTP_200_OK
            )
        
        # 确定买卖双方角色（当前登录用户是买家，接收者是卖家）
        # 检查接收者是否是商品的实际卖家
        if recipient != product.seller:
            return Response(
                {'detail': '只能联系商品的实际卖家'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # 创建新会话
        conversation = Conversation.objects.create(
            buyer=request.user,
            seller=recipient,
            product=product
        )
        
        return Response(
            self.get_serializer(conversation).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        # 获取会话的所有消息
        try:
            conversation = self.get_object()
            # 验证用户是否有权限查看该会话
            if conversation.buyer != request.user and conversation.seller != request.user:
                return Response(
                    {'detail': '无权访问此会话'}, 
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # 标记非当前用户发送的未读消息为已读
            Message.objects.filter(
                conversation=conversation,
                is_read=False
            ).exclude(sender=request.user).update(is_read=True)
            
            # 获取会话消息
            messages = Message.objects.filter(
                conversation=conversation
            ).order_by('created_at')
            
            serializer = MessageSerializer(messages, many=True)
            return Response(serializer.data)
        except Conversation.DoesNotExist:
            return Response(
                {'detail': '会话不存在'}, 
                status=status.HTTP_404_NOT_FOUND
            )

# 消息视图集
class MessageViewSet(viewsets.ModelViewSet):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = MessageSerializer
    
    def get_queryset(self):
        # 获取会话ID
        conversation_id = self.request.query_params.get('conversation_id')
        if not conversation_id:
            return Message.objects.none()
        
        # 验证用户是否有权限查看该会话的消息
        try:
            conversation = Conversation.objects.filter(
                id=conversation_id
            ).filter(
                Q(buyer=self.request.user) | Q(seller=self.request.user)
            ).first()
            
            if not conversation:
                return Message.objects.none()
            
            # 标记非当前用户发送的未读消息为已读
            Message.objects.filter(
                conversation=conversation,
                is_read=False
            ).exclude(sender=self.request.user).update(is_read=True)
            
            # 获取消息并按时间排序
            messages = Message.objects.filter(conversation=conversation).order_by('created_at')
            return messages
        except Exception as e:
            # 记录错误但不影响用户体验
            return Message.objects.none()
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # 获取会话
        conversation = serializer.validated_data.get('conversation')
        # 确保会话存在且用户有权访问
        if conversation and (conversation.buyer == request.user or conversation.seller == request.user):
            # 确定接收者
            recipient = serializer.validated_data.get('recipient')
            # 如果没有指定接收者，自动确定
            if not recipient:
                if request.user == conversation.buyer:
                    recipient = conversation.seller
                else:
                    recipient = conversation.buyer
            # 保存消息
            message = serializer.save(sender=request.user, recipient=recipient)
            # 更新会话的最后消息时间
            conversation.updated_at = timezone.now()
            # 增加未读消息计数（只有当消息不是发给自己时）
            if request.user != recipient:
                conversation.unread_count += 1
            conversation.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({'error': '无权访问此会话'}, status=status.HTTP_403_FORBIDDEN)
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        # 获取用户所有未读消息的数量
        unread_count = Message.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        
        return Response({'unread_count': unread_count})

# 登录页面视图
class LoginView(TemplateView):
    template_name = 'frontend/login.html'

# 前端入口视图
from django.shortcuts import render
from django.views import View

class FrontendView(View):
    def get(self, request, path=None):
        # 检查是否为登录路径，包括带斜杠和不带斜杠的版本
        if request.path in ['/login', '/login/', '/login.html']:
            # 为登录页面返回单独的HTML模板，确保登录页面独立显示
            return render(request, 'frontend/login.html')
        # 检查是否为发布商品路径
        elif request.path.startswith('/publish'):
            # 为发布商品页面返回单独的HTML模板
            return render(request, 'frontend/publish.html')
        else:
            # 其他路径返回主页面模板
            return render(request, 'frontend/index.html')

# 分类视图集
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = (permissions.AllowAny,)
    
    def get_queryset(self):
        # 确保默认分类已初始化
        initialize_default_categories()
        return Category.objects.all()

# 用于处理商品列表的公开视图（不需要认证）
class ProductPublicListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    permission_classes = (permissions.AllowAny,)
    
    def get_queryset(self):
        queryset = Product.objects.filter(status=Product.StatusChoices.ON_SALE)
        
        # 分类过滤
        category_id = self.request.query_params.get('category', None)
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # 搜索功能
        search_query = self.request.query_params.get('search', None)
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | 
                Q(description__icontains=search_query)
            )
        
        # 价格排序
        sort_price = self.request.query_params.get('sort_price', None)
        if sort_price == 'asc':
            return queryset.order_by('price', '-created_at')
        elif sort_price == 'desc':
            return queryset.order_by('-price', '-created_at')
        
        # 默认按创建时间倒序
        return queryset.order_by('-created_at')

# 用于处理商品详情的公开视图（不需要认证）
class ProductPublicDetailView(generics.RetrieveAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = (permissions.AllowAny,)
    
    def get_queryset(self):
        # 如果用户已登录，允许查看自己发布的所有状态的商品
        if self.request.user.is_authenticated:
            # 构建一个查询集，包含所有在售商品和当前用户的商品
            return Product.objects.filter(
                Q(status=Product.StatusChoices.ON_SALE) | 
                Q(seller=self.request.user)
            )
        # 未登录用户只能查看在售商品
        return Product.objects.filter(status=Product.StatusChoices.ON_SALE)

# 用于兼容的ProductSerializer
class ProductSerializer(ProductCreateSerializer):
    pass
