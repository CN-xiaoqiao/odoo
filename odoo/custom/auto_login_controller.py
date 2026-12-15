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

            # 查找用户
            user = env['res.users'].search([('login', '=', login)], limit=1)

            # 如果用户不存在，创建用户
            if not user:
                # 获取基础用户权限组（非管理员，只能看自己的数据）
                base_groups = env['res.groups'].search([
                    '|',
                    ('name', 'ilike', 'User: Own Documents Only'),
                    ('name', 'ilike', 'User'),
                    ('privilege_id', '!=', False)
                ])

                # 排除管理员权限
                base_groups = base_groups.filtered(
                    lambda g: 'Administrator' not in g.name and 'Admin' not in g.name
                )

                # 创建用户（使用随机密码）
                import secrets
                random_password = secrets.token_urlsafe(32)

                user = env['res.users'].create({
                    'name': login,
                    'login': login,
                    'password': random_password,
                    'groups_id': [(6, 0, base_groups.ids)],
                })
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
