import requests
import json

def test_product_list_api():
    """测试商品列表API"""
    print("测试商品列表API...")
    url = "http://127.0.0.1:8000/api/public/products/"
    try:
        response = requests.get(url)
        print(f"响应状态码: {response.status_code}")
        
        # 尝试解析JSON
        try:
            data = response.json()
            print("响应数据:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        except json.JSONDecodeError:
            print("响应不是有效的JSON格式")
            print(f"响应内容: {response.text}")
            
        return response.status_code
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None

def test_product_detail_api(product_id=1):
    """测试商品详情API"""
    print(f"\n测试商品详情API (ID: {product_id})...")
    url = f"http://127.0.0.1:8000/api/public/products/{product_id}/"
    try:
        response = requests.get(url)
        print(f"响应状态码: {response.status_code}")
        
        # 尝试解析JSON
        try:
            data = response.json()
            print("响应数据:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        except json.JSONDecodeError:
            print("响应不是有效的JSON格式")
            print(f"响应内容: {response.text}")
            
        return response.status_code
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None

if __name__ == "__main__":
    print("开始测试后端API...")
    print("="*50)
    
    # 测试商品列表API
    list_status = test_product_list_api()
    
    # 测试商品详情API
    detail_status = test_product_detail_api()
    
    print("\n" + "="*50)
    print("API测试完成")
    print(f"商品列表API状态: {'成功' if list_status == 200 else '失败'}")
    print(f"商品详情API状态: {'成功' if detail_status == 200 else '失败'}")
    
    if list_status != 200 or detail_status != 200:
        print("\n可能的问题:")
        print("1. 后端服务器未运行")
        print("2. API路径不正确")
        print("3. 后端API未正确配置")
        print("4. 可能存在权限或CORS配置问题")