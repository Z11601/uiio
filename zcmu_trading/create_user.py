import os
import sys

# 添加Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zcmu_trading.settings')

# 导入Django
import django
django.setup()

# 导入用户模型
from trading.models import User

# 查看模型字段
print('User模型字段:', [field.name for field in User._meta.get_fields()])

# 创建用户
try:
    # 使用正确的字段名
    user = User.objects.create_user(
        username='student',
        student_id='2021100001',
        password='zcmu123456'
    )
    # 其他字段单独设置
    user.phone_number = '13800138000'
    user.real_name = '张三'
    user.email = 'student@zcmu.edu.cn'
    user.save()
    print('用户创建成功！')
    print('用户名: student')
    print('密码: zcmu123456')
    print('学号: 2021100001')
except Exception as e:
    print(f'创建用户失败: {e}')