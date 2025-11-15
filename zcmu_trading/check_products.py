import os
import sys

# 添加Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zcmu_trading.settings')

# 导入Django
import django
django.setup()

# 导入商品模型
from trading.models import Product

print("查询数据库中的商品数据：")
print("-" * 50)

# 获取商品总数
product_count = Product.objects.count()
print(f"商品总数: {product_count}")
print("\n所有商品详情：")
print("-" * 50)

# 遍历所有商品并打印信息
for i, product in enumerate(Product.objects.all(), 1):
    print(f"\n商品 {i}:")
    print(f"  ID: {product.id}")
    print(f"  标题: {product.title}")
    print(f"  价格: ¥{product.price}")
    print(f"  状态: {product.get_status_display()}")
    print(f"  新旧程度: {product.get_condition_display()}")
    print(f"  发布时间: {product.created_at}")
    print(f"  卖家: {product.seller.student_id} - {product.seller.real_name}")
    print(f"  分类: {product.category.name if product.category else '未分类'}")

print("\n查询完成！")