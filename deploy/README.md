# Odoo 19 开发与生产部署

在仓库根目录运行以下命令。需要 Docker Compose v2 和 Bash。两套配置使用官方 `odoo:19.0` 和 `postgres:18` 镜像，共用仓库内的 [自定义插件](../custom-addons/custom/)。镜像不会自动加载本仓库里的 Odoo 核心源码改动。

| 环境 | Compose 项目 | Odoo 与数据库存储 | 端口 |
| --- | --- | --- | --- |
| [dev](dev/) | `odoo19-dev` | Docker 命名卷 | 本机 8069 |
| [prod](prod/) | `odoo19-prod` | `/docker/odoo/odoo-data` 和 `/docker/odoo/postgres-data` | 默认本机 8069 和 8072 |

两套配置都占用 8069 端口。同一台主机切换环境时先停止原服务。脚本不带环境参数时使用 `dev`。

## 首次配置

选择环境后，将两个模板复制为本地配置。下面的命令会保留已有文件。部署到服务器时将第一行改成 `target=prod`。

```bash
target=dev
cp -n "deploy/$target/.env.example" "deploy/$target/.env"
cp -n "deploy/$target/odoo.conf.example" "deploy/$target/odoo.conf"
```

模板中的两个密码均为空。请分别填写不同的随机密码，并限制配置文件的读取权限，确保容器内的 Odoo 用户能读取 `odoo.conf`。

- 在 `.env` 填写 `POSTGRES_PASSWORD`。Compose 将同一个值传给数据库和 Odoo。已有数据库请使用原数据库角色的密码，修改此值不会重置已有密码。
- 在 `odoo.conf` 填写 `admin_passwd`。这是 Odoo 的数据库管理主密码，应用管理员的登录密码在创建数据库时单独设置。

启动脚本会拒绝缺少密码的配置。Git 忽略两份本地配置。请勿把填写过密码的文件覆盖回模板。

## 开发环境

```bash
./deploy/start.sh dev
./deploy/ps.sh dev
docker compose -f deploy/dev/docker-compose.yml logs -f odoo
./deploy/stop.sh dev
```

启动后访问 [本机 Odoo](http://127.0.0.1:8069)。停止脚本会保留数据卷。从上一版开发配置升级时，沿用 `odoo19-dev` 命名卷，把原 `deploy/.env` 和 `deploy/config/odoo.conf` 中的配置迁移到 `deploy/dev/`。

## Linux 生产环境

1. 切换旧服务前，备份数据库和对应的 Odoo 文件存储。核对下列路径与实际存储位置，停止原容器，避免两个数据库实例同时使用同一数据目录。
2. 新服务器先创建宿主机目录，并按容器用户设置读写权限。已有数据时确认 PostgreSQL 主版本为 18，挂载根目录为 `/var/lib/postgresql`。
3. `/docker/odoo/addons` 用于站点的其他模块。原 `/docker/odoo/custom` 不再单独挂载。自定义登录模块只保留仓库内一份，配置中默认不预加载它。

```bash
mkdir -p /docker/odoo/{addons,odoo-data,postgres-data}
```

离线部署时，先在镜像归档文件所在目录导入镜像。

```bash
docker load -i odoo-19.0.tar
docker load -i postgres-18.tar
```

在仓库根目录完成 `prod` 的首次配置后启动。

```bash
./deploy/start.sh prod
./deploy/ps.sh prod
docker compose -f deploy/prod/docker-compose.yml logs -f odoo
```

### HTTPS 与 WebSocket

将 [Nginx 模板](prod/nginx.conf.example) 复制为服务器的站点配置，在 Nginx 的 `http` 块中引入。替换示例域名和证书路径，安装有效证书，执行 `nginx -t` 检查通过后再重载。Nginx 由宿主机管理。

默认 Nginx 与 Odoo 同机。HTTP 请求转发至 8069，WebSocket 和长轮询转发至 8072。使用独立的 Nginx 主机时，将 `prod/.env` 中的 `ODOO_BIND_IP` 改为 Odoo 主机的内网地址，更新两个上游地址，并只允许代理主机访问这两个端口。

**登录插件尚未完成服务端身份校验。** Nginx 模板默认拒绝 `/custom/` 请求。已有数据库若安装过此模块，仍可能加载登录接口，请在对外开放前核查并停用，避免直接暴露 Odoo 端口。

停止生产服务使用 `./deploy/stop.sh prod`。宿主机数据目录会保留。
