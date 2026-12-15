# Custom 目录说明

## 文件列表

```
custom/
├── auto_login.html              # 前端自动登录页面
├── auto_login_controller.py     # 后端控制器（需要加载）
└── README.md                    # 本文档
```

## 功能说明

### 1. 自动创建用户并登录

- 如果用户不存在，自动创建
- 新用户默认拥有所有应用权限
- 自动登录到 Odoo 系统

## 安装步骤

### 1. 加载自定义控制器

在 `odoo.conf` 中添加：

```ini
[options]
server_wide_modules = web,custom
```

或者在启动命令中添加：

```bash
./odoo-bin --load=web,custom
```

### 2. 创建 `__init__.py`

在 `custom/` 目录创建：

```python
# custom/__init__.py
from . import auto_login_controller
```

### 3. 重启 Odoo

```bash
docker restart odoo19
```

## 使用方法

访问 URL：

```
http://localhost:8069/custom/auto_login.html
```

系统会：
1. 从主系统获取 `userId`
2. 检查用户是否存在
3. 不存在则创建用户（拥有所有权限）
4. 自动登录并跳转到 `/web`

## API 接口

### `/custom/auto_create_login`

**请求：**
```json
{
  "jsonrpc": "2.0",
  "method": "call",
  "params": {
    "db": "xutai",
    "login": "username",
    "password": "password"
  }
}
```

**响应（成功）：**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "uid": 2,
    "username": "username",
    "session_id": "..."
  }
}
```

**响应（失败）：**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "error": "错误信息"
  }
}
```

## 权限说明

新创建的用户会自动获得：
- ✅ 所有应用的访问权限
- ✅ 所有功能模块的权限
- ✅ 完整的系统权限

如需自定义权限，修改 `auto_login_controller.py` 中的：

```python
# 获取特定权限组
groups = env['res.groups'].search([
    ('name', 'in', ['User', 'Sales Manager'])
])

user = env['res.users'].create({
    'groups_id': [(6, 0, groups.ids)],
})
```

## 故障排查

### 1. 接口 404

确认已加载 custom 模块：
```bash
grep "custom" odoo.conf
```

### 2. 权限错误

检查日志：
```bash
docker logs odoo19 | grep "auto_create_login"
```

### 3. 用户创建失败

查看数据库：
```sql
SELECT login FROM res_users WHERE login = 'username';
```
