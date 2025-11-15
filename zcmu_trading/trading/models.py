from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

# 自定义用户模型，扩展学号字段
class User(AbstractUser):
    # 学号作为唯一标识符
    student_id = models.CharField(
        max_length=20, 
        unique=True, 
        verbose_name='学号',
        help_text='贵州中医药大学学号'
    )
    # 真实姓名
    real_name = models.CharField(
        max_length=50, 
        verbose_name='真实姓名'
    )
    # 手机号
    phone_number = models.CharField(
        max_length=11, 
        verbose_name='手机号'
    )
    # 用户头像
    avatar = models.ImageField(
        upload_to='avatars/', 
        null=True, 
        blank=True, 
        verbose_name='头像'
    )
    # 注册时间
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='注册时间'
    )
    
    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户'
    
    def __str__(self):
        return f'{self.student_id} - {self.real_name}'

# 商品分类模型
class Category(models.Model):
    name = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name='分类名称'
    )
    description = models.CharField(
        max_length=200, 
        null=True, 
        blank=True, 
        verbose_name='分类描述'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='创建时间'
    )
    
    class Meta:
        verbose_name = '商品分类'
        verbose_name_plural = '商品分类'
    
    def __str__(self):
        return self.name

# 商品图片模型
class ProductImage(models.Model):
    image = models.ImageField(
        upload_to='product_images/', 
        verbose_name='商品图片'
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='上传时间'
    )
    
    class Meta:
        verbose_name = '商品图片'
        verbose_name_plural = '商品图片'
    
    def __str__(self):
        return f'图片 {self.id}'

# 商品模型
class Product(models.Model):
    # 商品状态枚举
    class StatusChoices(models.IntegerChoices):
        ON_SALE = 0, '在售'
        SOLD_OUT = 1, '已售'
        OFF_SHELF = 2, '下架'
    
    # 基本信息
    title = models.CharField(
        max_length=200, 
        verbose_name='商品标题'
    )
    description = models.TextField(
        verbose_name='商品描述'
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name='商品价格'
    )
    
    # 关联关系
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='products', 
        verbose_name='卖家'
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='products', 
        verbose_name='商品分类'
    )
    images = models.ManyToManyField(
        ProductImage, 
        related_name='products', 
        verbose_name='商品图片'
    )
    
    # 状态信息
    status = models.IntegerField(
        choices=StatusChoices.choices, 
        default=StatusChoices.ON_SALE, 
        verbose_name='商品状态'
    )
    
    # 时间信息
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='发布时间'
    )
    updated_at = models.DateTimeField(
        auto_now=True, 
        verbose_name='更新时间'
    )
    
    # 联系方式
    contact_phone = models.CharField(
        max_length=11, 
        verbose_name='联系电话'
    )
    contact_description = models.CharField(
        max_length=200, 
        null=True, 
        blank=True, 
        verbose_name='联系方式描述'
    )
    
    # 商品详情信息
    condition = models.CharField(
        max_length=20, 
        verbose_name='新旧程度',
        choices=[('brand_new', '全新'), ('like_new', '几乎全新'), 
                 ('good', '良好'), ('fair', '一般'), ('poor', '较差')],
        default='good',
        help_text='商品的新旧程度'
    )
    trade_method = models.JSONField(
        verbose_name='交易方式',
        default=list,
        help_text='交易方式，如线上支付、线下自提等'
    )
    trade_location = models.CharField(
        max_length=200, 
        verbose_name='交易地点',
        blank=True,
        default='',
        help_text='交易地点描述'
    )
    
    class Meta:
        verbose_name = '商品'
        verbose_name_plural = '商品'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title

# 站内信会话模型
class Conversation(models.Model):
    # 参与者
    buyer = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='buyer_conversations',
        verbose_name='买家'
    )
    seller = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='seller_conversations',
        verbose_name='卖家'
    )
    # 关联的商品
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='conversations',
        verbose_name='商品'
    )
    # 未读消息数
    unread_count = models.IntegerField(
        default=0,
        verbose_name='未读消息数'
    )
    # 创建时间和更新时间
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新时间'
    )
    
    class Meta:
        verbose_name = '会话'
        verbose_name_plural = '会话'
        unique_together = ('buyer', 'seller', 'product')  # 确保一个商品的买卖双方只有一个会话
    
    def __str__(self):
        return f'会话: {self.buyer} - {self.seller} (商品: {self.product.title})'

# 站内信消息模型
class Message(models.Model):
    # 关联的会话
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='会话'
    )
    # 发送者
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='发送者'
    )
    # 接收者
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages',
        null=True,
        blank=True,
        verbose_name='接收者'
    )
    # 消息内容
    content = models.TextField(
        verbose_name='消息内容'
    )
    # 是否已读
    is_read = models.BooleanField(
        default=False,
        verbose_name='已读'
    )
    # 发送时间
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='发送时间'
    )
    
    class Meta:
        verbose_name = '消息'
        verbose_name_plural = '消息'
        ordering = ['created_at']  # 按时间顺序排列
    
    def __str__(self):
        return f'消息: {self.sender} - {self.created_at}'

# 初始化默认分类数据
def initialize_default_categories():
    default_categories = [
        {'name': '教材图书', 'description': '各类教材、课外书籍等'},
        {'name': '数码电子', 'description': '手机、电脑、平板等数码产品'},
        {'name': '衣物鞋帽', 'description': '各类服装、鞋子、帽子等'},
        {'name': '生活用品', 'description': '日常生活用品'},
        {'name': '体育器材', 'description': '各类运动器材'},
        {'name': '其他', 'description': '其他类型的二手商品'},
    ]
    
    for cat_data in default_categories:
        Category.objects.get_or_create(**cat_data)
