# Odoo 单点登录使用说明

## 使用方式

### 方式1：URL 参数登录（推荐）

访问以下 URL 自动登录：

```
http://localhost:8069/custom/auto_login.html?username=admin&token=admin&db=xutai
```

**参数说明：**
- `username` 或 `userId`: 用户登录名
- `token`: 用户密码（可选，默认使用 default_password）
- `db`: 数据库名（可选，默认 xutai）

### 方式2：从主系统跳转

在主系统中添加跳转链接：

```html
<a href="http://localhost:8069/custom/auto_login.html?username=admin&token=admin">
    进入 Odoo 系统
</a>
```

### 方式3：使用 iframe 嵌入

```html
<iframe
    src="http://localhost:8069/custom/auto_login.html?username=admin&token=admin"
    width="100%"
    height="800px">
</iframe>
```

## 安全建议

### 1. 使用 API Key 替代密码

修改 Odoo 用户，生成 API Key：

```python
# 在 Odoo Shell 中执行
user = env['res.users'].search([('login', '=', 'admin')])
api_key = env['res.users.apikeys'].create({
    'user_id': user.id,
    'name': 'SSO Key',
})
print(api_key.key)  # 使用这个 key 作为 token
```

### 2. 使用 JWT Token

创建 JWT Token 传递：

```javascript
// 主系统生成 JWT
const jwt = require('jsonwebtoken');
const token = jwt.sign(
    { username: 'admin', exp: Math.floor(Date.now() / 1000) + 3600 },
    'your_secret_key'
);

// 跳转到 Odoo
window.location.href = `http://odoo.com/custom/auto_login.html?username=admin&token=${token}`;
```

### 3. 配置 Nginx 反向代理

限制 auto_login.html 只能从内网访问：

```nginx
location /custom/auto_login.html {
    allow 192.168.0.0/16;
    deny all;
    proxy_pass http://odoo:8069;
}
```

## 高级配置

### 使用 Session 共享

如果主系统和 Odoo 在同一域名下，可以共享 Session：

```python
# 在主系统设置 Cookie
response.set_cookie('odoo_session', session_id, domain='.example.com')

# Odoo 读取 Cookie 自动登录
```

### 使用 OAuth2

安装 `auth_oauth` 模块，配置 OAuth Provider。

## 故障排查

### 1. 登录失败

检查用户名和密码是否正确：

```bash
docker exec odoo_postgres psql -U odoo -d xutai -c "SELECT login FROM res_users;"
```

### 2. 跨域问题

配置 Odoo CORS：

```python
# odoo.conf
[options]
proxy_mode = True
```

### 3. 数据库连接失败

确认数据库名称正确：

```bash
docker exec odoo_postgres psql -U odoo -c "\l"
```

## 示例代码

### PHP 主系统集成

```php
<?php
$username = $_SESSION['user']['username'];
$token = $_SESSION['user']['token'];
$odoo_url = "http://odoo.example.com/custom/auto_login.html";
$redirect_url = "$odoo_url?username=$username&token=$token";

header("Location: $redirect_url");
?>
```

### Java 主系统集成

```java
String username = session.getAttribute("username");
String token = session.getAttribute("token");
String odooUrl = "http://odoo.example.com/custom/auto_login.html";
String redirectUrl = String.format("%s?username=%s&token=%s", odooUrl, username, token);

response.sendRedirect(redirectUrl);
```

### Node.js 主系统集成

```javascript
app.get('/goto-odoo', (req, res) => {
    const username = req.session.username;
    const token = req.session.token;
    const odooUrl = `http://odoo.example.com/custom/auto_login.html?username=${username}&token=${token}`;
    res.redirect(odooUrl);
});
```
