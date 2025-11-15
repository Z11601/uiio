import requests
import time

def test_api(url, label="API"):
    """测试单个API端点"""
    print(f"\n{'='*50}")
    print(f"测试 {label}: {url}")
    print(f"{'='*50}")
    
    try:
        start_time = time.time()
        response = requests.get(url)
        elapsed = time.time() - start_time
        
        print(f"状态码: {response.status_code}")
        print(f"响应时间: {elapsed:.3f} 秒")
        print(f"内容类型: {response.headers.get('Content-Type', '未知')}")
        
        # 尝试解析JSON
        if 'application/json' in response.headers.get('Content-Type', ''):
            try:
                data = response.json()
                print("✓ JSON解析成功")
                
                # 打印数据信息
                if isinstance(data, list):
                    print(f"返回数组长度: {len(data)}")
                    if len(data) > 0:
                        print(f"第一个元素示例: {str(data[0])[:200]}...")
                elif isinstance(data, dict):
                    print(f"返回对象键数量: {len(data.keys())}")
                    print(f"键列表: {list(data.keys())}")
                    # 如果有results字段且是数组
                    if 'results' in data and isinstance(data['results'], list):
                        print(f"results数组长度: {len(data['results'])}")
                return True, data
            except Exception as json_error:
                print(f"✗ JSON解析失败: {json_error}")
                print(f"响应内容前200字符: {response.text[:200]}...")
                return False, None
        else:
            print("✗ 非JSON响应")
            print(f"响应内容前200字符: {response.text[:200]}...")
            return False, None
            
    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return False, None

def main():
    """测试所有API端点"""
    base_url = "http://localhost:8000"
    
    # 测试所有可能的API路径组合
    api_paths = [
        # 商品列表API
        ("/products/", "商品列表1"),
        ("/api/products/", "商品列表2"),
        ("/public/products/", "商品列表3"),
        
        # 分类API
        ("/categories/", "分类列表1"),
        ("/api/categories/", "分类列表2"),
        
        # 商品详情API (使用ID=1)
        ("/products/1/", "商品详情1"),
        ("/api/products/1/", "商品详情2"),
        ("/public/products/1/", "商品详情3"),
    ]
    
    # 测试每个API路径
    for path, label in api_paths:
        success, data = test_api(base_url + path, label)
        # 对于成功的API，保存结果供参考
        if success:
            print("✓ API测试成功")
        print()
    
    print("\n" + "="*50)
    print("所有API测试完成")
    print("="*50)

if __name__ == "__main__":
    print("开始测试API端点...\n")
    main()