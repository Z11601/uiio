import requests
import os

# 测试图片URL是否可访问
def test_image_access():
    print("=== 开始测试图片URL访问 ===")
    
    # 从测试结果中获取的图片URL
    image_url = "http://127.0.0.1:8000/media/product_images/test_image_nsbYA1O.svg"
    print(f"测试图片URL: {image_url}")
    
    try:
        # 发送HEAD请求检查URL是否可访问
        head_response = requests.head(image_url)
        print(f"HEAD请求状态码: {head_response.status_code}")
        print(f"响应头: {dict(head_response.headers)}")
        
        # 发送GET请求获取图片内容
        print("\n发送GET请求获取图片内容...")
        get_response = requests.get(image_url)
        print(f"GET请求状态码: {get_response.status_code}")
        
        if get_response.status_code == 200:
            # 检查响应内容类型
            content_type = get_response.headers.get('Content-Type')
            print(f"内容类型: {content_type}")
            
            # 检查内容长度
            content_length = len(get_response.content)
            print(f"内容长度: {content_length} 字节")
            
            # 保存图片到本地用于验证
            with open('downloaded_test_image.svg', 'wb') as f:
                f.write(get_response.content)
            print("图片已保存到 downloaded_test_image.svg")
            
            # 检查媒体目录是否存在
            media_dir = "d:\Al校园智能休应用创新设计大赛\校园二手交易平台\zcmu_trading\media\product_images"
            if os.path.exists(media_dir):
                print(f"\n媒体目录存在: {media_dir}")
                # 列出目录中的文件
                files = os.listdir(media_dir)
                print(f"目录中的文件 ({len(files)}个):")
                for file in files:
                    file_path = os.path.join(media_dir, file)
                    file_size = os.path.getsize(file_path)
                    print(f"- {file} ({file_size}字节)")
            else:
                print(f"\n警告: 媒体目录不存在: {media_dir}")
        else:
            print(f"获取图片失败，状态码: {get_response.status_code}")
            print(f"响应内容: {get_response.text[:200]}...")
            
    except Exception as e:
        print(f"请求出错: {str(e)}")
    
    print("\n=== 测试结束 ===")

if __name__ == "__main__":
    test_image_access()