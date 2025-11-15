import subprocess
import time

# 启动Django开发服务器
print("正在启动Django开发服务器...")
process = subprocess.Popen(
    ['python', 'manage.py', 'runserver', '0.0.0.0:8000'],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# 等待服务器启动
print("服务器正在启动中，请稍候...")
time.sleep(5)

# 打印服务器状态
print("服务器已启动，请访问 http://localhost:8000/login/")
print("按Ctrl+C终止服务器...")

try:
    # 持续运行
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("正在关闭服务器...")
    process.terminate()
    process.wait()
    print("服务器已关闭")