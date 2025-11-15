# ngrok 公网访问配置指南

## 1. 为什么需要 ngrok authtoken？

ngrok 提供免费和付费版本，使用 authtoken 可以：
- 获得更长的会话时长（免费版会话有限时）
- 提供更稳定的连接
- 支持更多并发连接
- 避免频繁的隧道地址变更

## 2. 获取 ngrok authtoken 步骤

### 步骤 1：注册 ngrok 账户

1. 打开浏览器，访问 [ngrok 官网](https://ngrok.com/)
2. 点击右上角的 "Sign up" 按钮
3. 输入您的邮箱地址，设置密码，然后点击 "Sign up"
4. 按照邮箱中的验证链接完成注册

### 步骤 2：登录并获取 authtoken

1. 登录您的 ngrok 账户
2. 登录后，进入 [Dashboard](https://dashboard.ngrok.com/)
3. 在左侧导航栏中，点击 "Your Authtoken"
4. 您将看到您的 authtoken，点击 "Copy" 按钮复制它

## 3. 设置 ngrok authtoken

您有两种方式设置 authtoken：

### 方式一：使用脚本交互式输入

直接运行我们的脚本，它会提示您输入 authtoken：

```bash
python start_public_access.py
```

然后按照提示输入您的 authtoken。

### 方式二：设置环境变量（推荐用于多次使用）

**Windows 系统：**

1. 按下 `Win + R`，输入 `cmd`，打开命令提示符
2. 输入以下命令（将 `YOUR_AUTHTOKEN` 替换为您的实际 authtoken）：
   ```
   setx NGROK_AUTHTOKEN "YOUR_AUTHTOKEN"
   ```
3. 关闭所有命令提示符窗口，重新打开后环境变量将生效

**macOS/Linux 系统：**

1. 打开终端
2. 编辑您的 shell 配置文件（如 `.bashrc`, `.zshrc` 等）
   ```bash
   nano ~/.bashrc  # 或 ~/.zshrc
   ```
3. 添加以下行（将 `YOUR_AUTHTOKEN` 替换为您的实际 authtoken）：
   ```bash
   export NGROK_AUTHTOKEN="YOUR_AUTHTOKEN"
   ```
4. 保存文件并运行：
   ```bash
   source ~/.bashrc  # 或 ~/.zshrc
   ```

## 4. 启动公网访问服务

1. 确保您的 Python HTTP 服务器正在运行（端口 8000）
2. 运行我们的公网访问脚本：
   ```bash
   python start_public_access.py
   ```
3. 脚本将自动配置 authtoken（如果环境变量已设置）并创建隧道
4. 您将看到类似这样的输出：
   ```
   ===== 校园二手交易平台公网访问服务 =====
   正在准备ngrok隧道...
   ngrok authtoken 设置成功
   正在创建隧道连接到本地8000端口...

   ✅ 隧道创建成功！
   📢 公网访问地址: https://xxxx-xx-xx-xx-xx.ngrok-free.app
   🔗 校园二手交易平台访问: https://xxxx-xx-xx-xx-xx.ngrok-free.app/simple_trading.html
   ```

5. 复制生成的公网访问地址，分享给需要访问的人

## 5. 注意事项

- **会话时长**：免费版的 ngrok 隧道会话有时间限制，超过后需要重新启动脚本
- **地址变更**：每次重新启动脚本，免费版的公网地址可能会改变
- **网络要求**：确保您的电脑可以访问互联网
- **安全提示**：公网访问会暴露您的本地服务，请确保您的应用程序是安全的
- **使用完成**：不再需要公网访问时，请按 `Ctrl+C` 停止脚本，关闭隧道

## 6. 故障排除

### 常见错误及解决方案

1. **认证错误**
   - 检查 authtoken 是否正确复制
   - 确保没有多余的空格或换行符

2. **连接失败**
   - 确认本地 HTTP 服务器是否正常运行在端口 8000
   - 检查防火墙是否允许 ngrok 连接

3. **隧道创建失败**
   - 检查您的网络连接
   - 如果使用免费版，可能达到了使用限制，稍后再试

4. **端口被占用**
   - 确保没有其他程序占用 8000 端口
   - 可以在脚本中修改端口号（如需帮助请联系技术支持）

## 7. 其他公网访问方案

如果 ngrok 不符合您的需求，您还可以考虑：

1. **云服务器部署**：将应用部署到阿里云、腾讯云等云服务器
2. **静态网站托管**：如果是纯静态网站，可以使用 GitHub Pages、Netlify 等
3. **路由器端口转发**：如果您有公网 IP，可以在路由器上设置端口转发

---

如有任何问题，请参考 [ngrok 官方文档](https://ngrok.com/docs) 或联系技术支持。