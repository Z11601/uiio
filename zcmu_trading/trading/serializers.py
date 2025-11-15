from rest_framework import serializers
from .models import User, Category, Product, ProductImage, Conversation, Message
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

# 用户注册序列化器
class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    
    class Meta:
        model = User
        fields = ('student_id', 'username', 'real_name', 'phone_number', 'password', 'password_confirm')
        extra_kwargs = {
            'username': {'required': True},
            'student_id': {'required': True},
            'real_name': {'required': True},
            'phone_number': {'required': True},
        }
    
    def validate_student_id(self, value):
        # 简单的学号格式验证，这里可以根据学校实际情况调整
        # 假设学号是10位数字
        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError("学号必须是10位数字")
        return value
    
    def validate_phone_number(self, value):
        # 手机号格式验证
        if not value.isdigit() or len(value) != 11:
            raise serializers.ValidationError("手机号必须是11位数字")
        return value
    
    def validate_password(self, value):
        # 使用Django的密码验证器
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(str(e))
        return value
    
    def validate(self, attrs):
        # 验证两次密码是否一致
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "两次输入的密码不一致"})
        return attrs
    
    def create(self, validated_data):
        # 移除确认密码字段
        validated_data.pop('password_confirm')
        # 创建用户
        user = User.objects.create_user(
            username=validated_data['username'],
            student_id=validated_data['student_id'],
            real_name=validated_data['real_name'],
            phone_number=validated_data['phone_number'],
            password=validated_data['password']
        )
        return user

# 用户登录序列化器
class UserLoginSerializer(serializers.Serializer):
    student_id = serializers.CharField(required=True)
    password = serializers.CharField(required=True, style={'input_type': 'password'})

# 用户信息序列化器
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'student_id', 'username', 'real_name', 'phone_number', 'avatar', 'created_at')
        read_only_fields = ('id', 'created_at')

# 商品图片序列化器
class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ('id', 'image')
        read_only_fields = ('id',)

# 分类序列化器
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'description')

# 商品列表序列化器（简化版）
class ProductListSerializer(serializers.ModelSerializer):
    seller = serializers.SlugRelatedField(slug_field='student_id', read_only=True)
    category = CategorySerializer(read_only=True)
    first_image = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ('id', 'title', 'price', 'status', 'created_at', 'seller', 'category', 'first_image')
    
    def get_first_image(self, obj):
        # 获取第一个图片的URL
        first_image = obj.images.first()
        if first_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url
        return None

# 商品详情序列化器
class ProductDetailSerializer(serializers.ModelSerializer):
    seller = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True)
    
    class Meta:
        model = Product
        fields = ('id', 'title', 'description', 'price', 'status', 'created_at', 'updated_at', 
                 'seller', 'category', 'images', 'contact_phone', 'contact_description',
                 'condition', 'trade_method', 'trade_location')

# 商品创建序列化器
class ProductCreateSerializer(serializers.ModelSerializer):
    # 使用FileField替代ImageField，这样可以接受所有文件类型（包括SVG）
    # 将required设置为False，允许不上传图片
    # 保持write_only=True，响应数据将使用其他序列化器
    images = serializers.ListField(
        child=serializers.FileField(),
        write_only=True,
        required=False,
        default=[]
    )
    
    class Meta:
        model = Product
        fields = ('title', 'description', 'price', 'category', 'contact_phone', 'contact_description', 
                 'condition', 'trade_method', 'trade_location', 'images')
    
    # 使用默认的create方法，让viewset的perform_create处理seller分配
    def create(self, validated_data):
        # 移除images字段，避免影响商品创建
        images_data = validated_data.pop('images', [])  # 添加默认值，避免keyerror
        
        # 处理trade_method字段，确保是JSON格式
        if 'trade_method' in validated_data:
            import json
            trade_method = validated_data.get('trade_method')
            if isinstance(trade_method, str):
                validated_data['trade_method'] = json.loads(trade_method)
        
        # 创建商品，seller将在perform_create中设置
        product = Product.objects.create(**validated_data)
        
        # 处理图片上传 - 确保图片正确保存并关联
        for image_data in images_data:
            # 创建ProductImage实例并保存图片
            product_image = ProductImage(image=image_data)
            product_image.save()  # 显式保存以确保文件被写入
            # 将图片添加到商品
            product.images.add(product_image)
        
        # 刷新实例以确保所有关联数据都已加载
        product.refresh_from_db()
        return product

# 商品更新序列化器
class ProductUpdateSerializer(serializers.ModelSerializer):
    images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Product
        fields = ('title', 'description', 'price', 'category', 'status', 'contact_phone', 'contact_description',
                 'condition', 'trade_method', 'trade_location', 'images')
    
    def update(self, instance, validated_data):
        # 处理trade_method字段，确保是JSON格式
        if 'trade_method' in validated_data:
            import json
            trade_method = validated_data.get('trade_method')
            if isinstance(trade_method, str):
                validated_data['trade_method'] = json.loads(trade_method)
        
        # 处理图片更新
        if 'images' in validated_data:
            images_data = validated_data.pop('images')
            # 清除旧图片关联
            instance.images.clear()
            # 添加新图片
            for image_data in images_data:
                product_image = ProductImage.objects.create(image=image_data)
                instance.images.add(product_image)
        # 更新其他字段
        return super().update(instance, validated_data)

# 消息序列化器
class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)
    conversation_id = serializers.IntegerField(write_only=True)
    recipient_id = serializers.IntegerField(write_only=True, required=False)
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    
    class Meta:
        model = Message
        fields = ('id', 'sender', 'recipient', 'content', 'is_read', 'created_at', 'conversation_id', 'recipient_id')
        read_only_fields = ('id', 'sender', 'recipient', 'is_read', 'created_at')
    
    def validate(self, data):
        conversation_id = data.get('conversation_id')
        recipient_id = data.get('recipient_id')
        
        try:
            conversation = Conversation.objects.get(id=conversation_id)
            # 确保当前用户是会话参与者
            user = self.context['request'].user
            if user != conversation.buyer and user != conversation.seller:
                raise serializers.ValidationError("无权访问此会话")
            
            # 如果指定了recipient_id，验证是否为会话的另一方
            if recipient_id:
                if recipient_id not in [conversation.buyer.id, conversation.seller.id]:
                    raise serializers.ValidationError("指定的接收者不是会话参与者")
                # 不能发送给自己
                if recipient_id == user.id:
                    raise serializers.ValidationError("不能发送消息给自己")
            
            return data
        except Conversation.DoesNotExist:
            raise serializers.ValidationError("会话不存在")
    
    def create(self, validated_data):
        conversation_id = validated_data.pop('conversation_id')
        recipient_id = validated_data.pop('recipient_id', None)
        conversation = Conversation.objects.get(id=conversation_id)
        
        # 如果没有指定recipient_id，自动确定
        if not recipient_id:
            user = self.context['request'].user
            if user == conversation.buyer:
                recipient = conversation.seller
            else:
                recipient = conversation.buyer
            validated_data['recipient'] = recipient
        else:
            validated_data['recipient'] = User.objects.get(id=recipient_id)
        
        return Message.objects.create(conversation=conversation, **validated_data)

# 会话序列化器
class ConversationSerializer(serializers.ModelSerializer):
    buyer = UserSerializer(read_only=True)
    seller = UserSerializer(read_only=True)
    product = ProductListSerializer(read_only=True)
    last_message = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    updated_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')
    unread_count = serializers.IntegerField(read_only=True, default=0)
    
    # 添加兼容字段，确保前端能正常工作
    initiator = serializers.SerializerMethodField()
    recipient = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = ('id', 'buyer', 'seller', 'initiator', 'recipient', 'product', 'unread_count', 'last_message', 'created_at', 'updated_at')
        read_only_fields = ('id', 'buyer', 'seller', 'initiator', 'recipient', 'product', 'unread_count', 'last_message', 'created_at', 'updated_at')
    
    def get_initiator(self, obj):
        # 对于前端兼容，initiator返回buyer
        return UserSerializer(obj.buyer).data if obj.buyer else None
    
    def get_recipient(self, obj):
        # 对于前端兼容，recipient返回seller
        return UserSerializer(obj.seller).data if obj.seller else None
    
    def get_last_message(self, obj):
        # 获取最后一条消息
        if hasattr(obj, 'last_message') and obj.last_message:
            last_msg = obj.last_message
            return {
                'content': last_msg.content,
                'created_at': last_msg.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'sender': last_msg.sender.id
            }
        # 从数据库获取作为备选
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content,
                'created_at': last_msg.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'sender': last_msg.sender.id
            }
        return None

# JWT Token响应序列化器
class TokenObtainPairResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()