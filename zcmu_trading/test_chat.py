#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试聊天功能脚本
"""

import os
import sys
import requests
import json
import time

# 设置环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zcmu_trading.settings')
import django
django.setup()

# Django设置
BASE_URL = 'http://127.0.0.1:8000/api'

# 假设存在的测试用户和商品数据
test_data = {
    'buyer_user': {
        'username': 'test_buyer',
        'password': 'test_password123'
    },
    'seller_user': {
        'username': 'test_seller',
        'password': 'test_password123'
    },
    'product_id': 1  # 假设存在的商品ID
}

def print_title(title):
    """打印标题"""
    print("=" * 60)
    print(f"{title.center(60)}")
    print("=" * 60)

def login(username, password):
    """用户登录"""
    print(f"\n尝试登录用户: {username}")
    try:
        response = requests.post(
            f'{BASE_URL}/auth/login/',
            data={'username': username, 'password': password}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"登录成功! 用户ID: {data.get('user', {}).get('id')}")
            return {
                'access': data.get('access'),
                'refresh': data.get('refresh'),
                'user_id': data.get('user', {}).get('id'),
                'username': data.get('user', {}).get('username')
            }
        else:
            print(f"登录失败: {response.status_code}")
            print(f"响应内容: {response.text}")
            return None
    except Exception as e:
        print(f"登录过程中出错: {str(e)}")
        return None

def create_or_get_conversation(buyer_token, seller_id, product_id):
    """创建或获取会话"""
    print(f"\n尝试创建或获取会话 (卖家ID: {seller_id}, 商品ID: {product_id})")
    headers = {
        'Authorization': f'Bearer {buyer_token}',
        'Content-Type': 'application/json'
    }
    data = {
        'recipient_id': seller_id,
        'product_id': product_id
    }
    
    try:
        response = requests.post(
            f'{BASE_URL}/conversations/create_or_get/',
            headers=headers,
            data=json.dumps(data)
        )
        
        print(f"API响应状态: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code in [200, 201]:
            conversation_data = response.json()
            print(f"会话创建/获取成功! 会话ID: {conversation_data.get('id')}")
            return conversation_data
        else:
            print(f"会话创建/获取失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"创建会话过程中出错: {str(e)}")
        return None

def send_message(token, conversation_id, content):
    """发送消息"""
    print(f"\n尝试发送消息到会话ID: {conversation_id}")
    print(f"消息内容: {content}")
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    data = {
        'conversation_id': conversation_id,
        'content': content
    }
    
    try:
        response = requests.post(
            f'{BASE_URL}/messages/',
            headers=headers,
            data=json.dumps(data)
        )
        
        print(f"API响应状态: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 201:
            message_data = response.json()
            print(f"消息发送成功! 消息ID: {message_data.get('id')}")
            return message_data
        else:
            print(f"消息发送失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"发送消息过程中出错: {str(e)}")
        return None

def get_conversation_messages(token, conversation_id):
    """获取会话消息"""
    print(f"\n尝试获取会话ID: {conversation_id} 的消息列表")
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(
            f'{BASE_URL}/conversations/{conversation_id}/messages/',
            headers=headers
        )
        
        print(f"API响应状态: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            messages = response.json()
            print(f"获取消息成功! 消息数量: {len(messages)}")
            return messages
        else:
            print(f"获取消息失败: {response.status_code}")
            return []
    except Exception as e:
        print(f"获取消息过程中出错: {str(e)}")
        return []

def main():
    """主函数"""
    print_title("校园二手交易平台 - 聊天功能测试")
    
    # 步骤1: 登录买家账号
    print_title("步骤1: 买家登录")
    buyer_auth = login(
        test_data['buyer_user']['username'],
        test_data['buyer_user']['password']
    )
    
    if not buyer_auth:
        print("\n[错误] 买家登录失败，测试终止")
        return
    
    # 步骤2: 登录卖家账号以获取卖家ID
    print_title("步骤2: 卖家登录")
    seller_auth = login(
        test_data['seller_user']['username'],
        test_data['seller_user']['password']
    )
    
    if not seller_auth:
        print("\n[警告] 卖家登录失败，将使用默认卖家ID")
        seller_id = 2  # 默认卖家ID
    else:
        seller_id = seller_auth['user_id']
    
    # 步骤3: 创建或获取会话
    print_title("步骤3: 创建或获取会话")
    conversation = create_or_get_conversation(
        buyer_auth['access'],
        seller_id,
        test_data['product_id']
    )
    
    if not conversation:
        print("\n[错误] 会话创建/获取失败，测试终止")
        return
    
    conversation_id = conversation['id']
    
    # 步骤4: 买家发送消息
    print_title("步骤4: 买家发送消息")
    buyer_message = send_message(
        buyer_auth['access'],
        conversation_id,
        f"你好，我对你的商品感兴趣，请问这个商品还在出售吗？"
    )
    
    # 步骤5: 获取消息列表
    print_title("步骤5: 获取会话消息")
    messages = get_conversation_messages(
        buyer_auth['access'],
        conversation_id
    )
    
    # 步骤6: 如果卖家登录成功，卖家也发送一条消息
    if seller_auth:
        print_title("步骤6: 卖家回复消息")
        seller_message = send_message(
            seller_auth['access'],
            conversation_id,
            f"你好，商品还在出售中，请问你有什么问题吗？"
        )
        
        # 步骤7: 再次获取消息列表
        print_title("步骤7: 再次获取会话消息")
        messages = get_conversation_messages(
            buyer_auth['access'],
            conversation_id
        )
    
    print_title("测试完成")
    print("\n测试结果总结:")
    print(f"- 买家登录: {'成功' if buyer_auth else '失败'}")
    print(f"- 卖家登录: {'成功' if seller_auth else '失败'}")
    print(f"- 会话创建/获取: {'成功' if conversation else '失败'}")
    print(f"- 买家消息发送: {'成功' if buyer_message else '失败'}")
    print(f"- 消息列表获取: {'成功' if messages else '失败'}")
    print(f"- 当前会话ID: {conversation_id}")
    print(f"- 当前消息数量: {len(messages)}")
    
    print("\n注意:")
    print("1. 请确保Django服务器正在运行 (http://127.0.0.1:8000)")
    print("2. 请确保数据库中有对应的测试用户和商品数据")
    print("3. 如需修改测试参数，请编辑脚本中的test_data字典")

if __name__ == '__main__':
    main()