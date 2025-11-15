import requests
import json
import sys

# 简单测试API，不包含文件上传
def test_api_basic():
    url = 'http://127.0.0.1:8000/api/products/'
    
    data = {
        'title': '测试商品无图片',
        'category': '1',
        'price': '15.80',
        'description': '基础测试商品',
        'status': 'available',
        'contact_phone': '13900139000',
        'condition': 'good'  # 使用good而不是new
    }
    
    print('=== 开始测试基础API（不包含图片）===')
    print('脚本正在运行...', flush=True)
    print(f'准备发送请求到: {url}')
    print(f'请求数据: {data}')
    
    try:
        print('正在发送请求...', flush=True)
        response = requests.post(url, data=data, timeout=10)
        
        # 打印详细结果
        print('\n=== 请求结果 ===')
        print(f'状态码: {response.status_code}')
        print(f'响应头: {dict(response.headers)}')
        
        try:
            response_json = response.json()
            print(f'响应内容(JSON): {json.dumps(response_json, ensure_ascii=False, indent=2)}')
        except json.JSONDecodeError:
            print(f'响应内容(文本): {response.text}')
            
        # 根据状态码判断成功或失败
        if response.status_code == 201:
            print('\n✅ 测试成功! 商品创建成功。')
        else:
            print(f'\n❌ 测试失败! 状态码: {response.status_code}')
            
        # 将结果写入文件以便查看
        with open('test_result.txt', 'w', encoding='utf-8') as f:
            f.write(f'URL: {url}\n')
            f.write(f'状态码: {response.status_code}\n')
            f.write(f'响应内容: {response.text}\n')
        print('\n结果已写入 test_result.txt 文件')
        
    except Exception as e:
        print(f'\n❌ 请求出错: {str(e)}')
        # 将错误信息写入文件
        with open('test_error.txt', 'w', encoding='utf-8') as f:
            f.write(f'错误类型: {type(e).__name__}\n')
            f.write(f'错误信息: {str(e)}\n')
        print('错误信息已写入 test_error.txt 文件')
        sys.exit(1)
    
    print('=== 测试结束 ===')

if __name__ == '__main__':
    test_api_basic()