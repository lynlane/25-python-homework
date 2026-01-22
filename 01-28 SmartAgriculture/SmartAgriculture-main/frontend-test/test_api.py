import http.client

# 创建连接
conn = http.client.HTTPConnection("localhost", 54311, timeout=10)

# 发送请求
try:
    conn.request("GET", "/api")
    # 获取响应
    response = conn.getresponse()
    print(f"状态码: {response.status}")
    print(f"响应内容: {response.read().decode()}")
except Exception as e:
    print(f"连接错误: {e}")
finally:
    # 关闭连接
    conn.close()