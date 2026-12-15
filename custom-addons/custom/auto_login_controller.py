# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo import SUPERUSER_ID
import logging

_logger = logging.getLogger(__name__)


class AutoLoginController(http.Controller):

    @http.route('/custom/auto_create_login', type='jsonrpc', auth='none', csrf=False)
    def auto_create_login(self, db, login):
        """单点登录：自动创建用户并登录（无需密码）"""
        try:
            # 连接数据库
            registry = http.db_list()
            if db not in registry:
                return {'error': '数据库不存在'}

            # 使用超级用户权限
            env = request.env(user=SUPERUSER_ID)

            # 确保数据库连接正确
            request.session.db = db

            # 查找用户
            user = env['res.users'].search([('login', '=', login)], limit=1)

            # 如果用户不存在，创建用户
            if not user:
                # 获取内部用户基础权限组
                internal_user_group = env.ref('base.group_user')

                # 获取各应用的"User: Own Documents Only"权限组
                app_groups = env['res.groups'].search([
                    ('name', 'ilike', 'User: Own Documents Only'),
                    ('privilege_id', '!=', False)
                ])

                # 合并权限组
                base_groups = internal_user_group | app_groups

                # 创建用户（使用随机密码）
                import secrets
                random_password = secrets.token_urlsafe(32)

                # 先创建基础用户
                user = env['res.users'].with_context(
                    no_reset_password=True,
                    mail_create_nosubscribe=True,
                    mail_create_nolog=True
                ).create({
                    'name': login,
                    'login': login,
                    'password': random_password,
                })

                # 再分配权限组
                user.write({'group_ids': [(6, 0, base_groups.ids)]})
                _logger.info(f'Created new user: {login}')

            # 直接设置 session，无需密码验证
            request.session.uid = user.id
            request.session.login = user.login
            request.session.db = db
            request.session.context = dict(env['res.users'].context_get())

            return env['ir.http'].with_user(user.id).session_info()

        except Exception as e:
            _logger.error(f'Auto login error: {str(e)}')
            return {'error': str(e)}
