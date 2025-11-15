from pyngrok import ngrok
import os
import time
import sys

def setup_ngrok_auth():
    """
    设置ngrok认证令牌
    优先级: 1. 环境变量 2. 用户输入
    """
    # 尝试从环境变量获取authtoken
    authtoken = os.environ.get("NGROK_AUTHTOKEN")
    
    if not authtoken:
        print("提示：使用ngrok需要注册账户并获取authtoken")
        print("请访问 https://ngrok.com/ 注册并获取您的authtoken")
        print("或者输入'跳过'使用免费版本（有限制）")
        
        user_input = input("请输入您的ngrok authtoken: ").strip()
        
        if user_input.lower() == '跳过' or user_input.lower() == 'skip':
            print("继续使用免费版本...")
            return False
        
        if user_input:
            authtoken = user_input
    
    if authtoken:
        try:
            ngrok.set_auth_token(authtoken)
            print("ngrok authtoken 设置成功")
            return True
        except Exception as e:
            print(f"设置authtoken时出错: {e}")
            return False
    
    return False

def main():
    print("===== 校园二手交易平台公网访问服务 =====")
    print("正在准备ngrok隧道...")
    
    # 设置认证
    has_auth = setup_ngrok_auth()
    
    if not has_auth:
        print("警告：未设置authtoken，将使用免费版本，可能有连接限制")
    
    try:
        # 创建HTTP隧道，连接到本地8000端口
        print("正在创建隧道连接到本地8000端口...")
        tunnel = ngrok.connect(8000)
        
        # 获取公网访问URL
        public_url = tunnel.public_url
        print("\n✅ 隧道创建成功！")
        print(f"📢 公网访问地址: {public_url}")
        print(f"🔗 校园二手交易平台访问: {public_url}/simple_trading.html")
        print("\n📝 使用说明:")
        print("  - 访问地址将在脚本运行期间保持可用")
        print("  - 请确保您的Python HTTP服务器正在运行 (http://localhost:8000)")
        print("  - 按Ctrl+C停止服务并关闭隧道")
        print("\n💡 提示: 注册ngrok账户获取authtoken可获得更多连接时长和稳定性")
        
        # 保持脚本运行以维持隧道
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n正在关闭隧道...")
    except Exception as e:
        print(f"\n❌ 创建隧道时出错: {e}")
        print("请检查您的网络连接和authtoken是否正确")
    finally:
        try:
            ngrok.kill()
            print("隧道已关闭")
        except:
            pass

if __name__ == "__main__":
    main()