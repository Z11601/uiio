import requests
import time
import subprocess
import sys

# 启动Django服务器
print("正在启动Django开发服务器...")
process = subprocess.Popen(
    ['python', 'manage.py', 'runserver', '0.0.0.0:8000'],
    cwd='d:\\Al校园智能休应用创新设计大赛\\校园二手交易平台\\zcmu_trading',
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# 等待服务器启动
print("等待服务器启动...")
time.sleep(3)

# 测试访问登录页面
try:
    print("正在测试访问登录页面...")
    response = requests.get('http://localhost:8000/login/', timeout=5)
    print(f"登录页面响应状态码: {response.status_code}")
    print(f"响应内容类型: {response.headers.get('Content-Type')}")
    print("\n登录页面访问成功！")
    print("\n请使用以下步骤访问登录页面：")
    print("1. 打开浏览器")
    print("2. 访问 http://localhost:8000/login/")
    print("3. 使用测试账号登录：")
    print("   - 用户名: testuser")
    print("   - 密码: testpassword123")
except Exception as e:
    print(f"访问登录页面时出错: {e}")
finally:
    # 关闭服务器
    print("\n正在关闭测试服务器...")
    process.terminate()
    process.wait()
    print("测试完成。")