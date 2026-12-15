# Odoo 19 本地部署

使用 Docker Compose v2 启动 Odoo 19 和 PostgreSQL 18。Odoo 服务使用官方镜像，挂载仓库中的 `custom-addons/`。修改仓库里的 Odoo 核心源码不会影响该镜像。

## 首次启动

从 Git 仓库根目录执行以下命令。Windows 用户可以使用 Git Bash。

```bash
cd deploy
cp -n .env.example .env
cp -n config/odoo.conf.example config/odoo.conf
```

设置两个不同的随机密码。将 PostgreSQL 密码填入 `.env` 的 `POSTGRES_PASSWORD`，将 Odoo 数据库管理主密码填入 `config/odoo.conf` 的 `admin_passwd`，替换 `CHANGE_ME`。这两个本地文件已由 Git 忽略。

```bash
./start.sh
./ps.sh
docker compose logs -f odoo
```

打开 [本机 Odoo](http://127.0.0.1:8069) 创建数据库。首次建库时使用上面设置的主密码，另外设置应用管理员的登录密码。

## 停止和数据保留

在 `deploy/` 运行 `./stop.sh` 停止服务，再次运行 `./start.sh` 可恢复。数据库和 Odoo 文件存放在 Compose 项目 `odoo19-dev` 的两个命名卷中。停止脚本会保留数据卷。

旧部署的 `odoo-data/` 和 `postgres-data/` 目录不会自动导入。需要沿用旧数据时，先备份并迁移数据库和对应的文件存储。两套服务都使用 8069 端口，不能同时启动。

## 自定义登录模块

Docker 挂载的插件位于 [custom-addons/custom](../custom-addons/custom/)，包含模块清单。另一个版本保留在 [odoo/custom](../odoo/custom/)，未挂载到容器。

**请勿在共享环境启用该插件。** 当前登录接口缺少服务端身份校验，可能导致账户冒用。模板默认不预加载 `custom`，端口只监听本机。插件目录中的旧示例不能作为身份校验已生效的依据。
