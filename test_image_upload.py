import requests
import json
import os

# 简单测试图片上传功能
def test_image_upload():
    url = 'http://127.0.0.1:8000/api/products/'
    
    # 测试SVG图片内容
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="200" height="200" xmlns="http://www.w3.org/2000/svg">
  <rect width="200" height="200" fill="#f0f0f0"/>
  <circle cx="100" cy="100" r="80" fill="#4CAF50"/>
  <text x="100" y="100" font-family="Arial" font-size="20" fill="white" text-anchor="middle" dominant-baseline="middle">测试图片</text>
</svg>'''
    
    # 创建临时SVG文件
    svg_path = 'temp_test_image.svg'
    with open(svg_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)
    
    try:
        # 基础商品数据
        data = {
            'title': '测试商品带图片',
            'category': '1',
            'price': '99.99',
            'description': '用于测试图片上传和显示的商品',
            'contact_phone': '13800138000',
            'condition': 'good',
            'trade_method': json.dumps(['线上支付', '线下自提']),
            'trade_location': '学校图书馆'
        }
        
        print('=== 开始测试图片上传 ===')
        print('准备发送带图片的请求...')
        
        # 使用multipart/form-data上传图片
        with open(svg_path, 'rb') as image_file:
            files = {'images': ('test_image.svg', image_file, 'image/svg+xml')}
            response = requests.post(url, data=data, files=files)
        
        # 打印详细结果
        print('\n=== 请求结果 ===')
        print(f'状态码: {response.status_code}')
        print(f'响应头: {dict(response.headers)}')
        
        # 保存响应到文件
        with open('image_upload_result.txt', 'w', encoding='utf-8') as f:
            f.write(f'URL: {url}\n')
            f.write(f'状态码: {response.status_code}\n')
            f.write(f'响应头: {dict(response.headers)}\n')
            
            try:
                response_json = response.json()
                json_content = json.dumps(response_json, ensure_ascii=False, indent=2)
                print(f'响应内容(JSON): {json_content}')
                f.write(f'响应内容(JSON): {json_content}\n')
            except json.JSONDecodeError:
                print(f'响应内容(文本): {response.text}')
                f.write(f'响应内容(文本): {response.text}\n')
        
        print('\n结果已写入 image_upload_result.txt 文件')
        
        # 如果成功创建商品，尝试获取详情
        if response.status_code == 201:
            try:
                product_id = response.json().get('id')
                if product_id:
                    print(f'\n=== 获取商品详情 (ID: {product_id}) ===')
                    detail_url = f'http://127.0.0.1:8000/api/public/products/{product_id}/'
                    detail_response = requests.get(detail_url)
                    
                    print(f'详情请求状态码: {detail_response.status_code}')
                    
                    # 保存详情响应
                    with open('product_detail_response.txt', 'w', encoding='utf-8') as f:
                        f.write(f'URL: {detail_url}\n')
                        f.write(f'状态码: {detail_response.status_code}\n')
                        
                        try:
                            detail_json = detail_response.json()
                            detail_content = json.dumps(detail_json, ensure_ascii=False, indent=2)
                            print(f'详情响应包含图片: {"images" in detail_json}')
                            if 'images' in detail_json:
                                print(f'图片数量: {len(detail_json["images"]) if detail_json["images"] else 0}')
                                if detail_json["images"]:
                                    print(f'第一张图片URL: {detail_json["images"][0].get("image")}')
                            f.write(f'详情内容: {detail_content}\n')
                        except json.JSONDecodeError:
                            f.write(f'详情内容: {detail_response.text}\n')
            except Exception as e:
                print(f'获取商品详情时出错: {e}')
        
    except Exception as e:
        print(f'\n❌ 请求出错: {str(e)}')
    finally:
        # 清理临时文件
        if os.path.exists(svg_path):
            try:
                os.remove(svg_path)
                print(f'\n已清理临时文件: {svg_path}')
            except:
                pass
    
    print('\n=== 测试结束 ===')

if __name__ == '__main__':
    test_image_upload()