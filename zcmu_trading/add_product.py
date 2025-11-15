import os
import sys

# 添加Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zcmu_trading.settings')

# 导入Django
import django
django.setup()

# 导入需要的模型
from trading.models import User, Product, Category

# 添加书包商品
try:
    # 检查是否有测试用户，如果没有则创建
    try:
        user = User.objects.get(username='student')
        print('使用已存在的测试用户:', user.username)
    except User.DoesNotExist:
        # 创建测试用户
        user = User.objects.create_user(
            username='student',
            student_id='2021100001',
            password='zcmu123456',
            real_name='张三',
            phone_number='13800138000',
            email='student@zcmu.edu.cn'
        )
        print('创建测试用户成功!')
    
    # 检查是否有"学习用品"分类，如果没有则创建
    try:
        category = Category.objects.get(name='学习用品')
        print('使用已存在的分类:', category.name)
    except Category.DoesNotExist:
        category = Category.objects.create(
            name='学习用品',
            description='各类学习相关物品'
        )
        print('创建分类成功!')
    
    # 创建商品
    product = Product.objects.create(
        title='书包',
        description='几乎全新的书包，使用时间很短，外观完好，功能正常。',
        price=60.00,
        seller=user,
        category=category,
        contact_phone='12545596248',
        contact_description='请直接电话联系，非诚勿扰',
        condition='like_new',  # 几乎全新
        trade_method=['线下自提', '线上支付'],
        trade_location='贵州中医药大学校园内'
    )
    
    print('\n商品添加成功!')
    print(f'商品ID: {product.id}')
    print(f'商品标题: {product.title}')
    print(f'商品价格: ¥{product.price}')
    print(f'商品状态: {product.get_status_display()}')
    print(f'新旧程度: {product.get_condition_display()}')
    print(f'联系电话: {product.contact_phone}')
    print(f'交易地点: {product.trade_location}')
    print(f'发布时间: {product.created_at}')
    print('\n您可以通过以下API访问该商品:')
    print(f'商品列表: http://127.0.0.1:8000/api/public/products/')
    print(f'商品详情: http://127.0.0.1:8000/api/public/products/{product.id}/')
    
except Exception as e:
    print(f'添加商品失败: {e}')
    import traceback
    traceback.print_exc()