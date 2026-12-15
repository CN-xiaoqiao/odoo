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

            # 设置数据库
            request.session.db = db

            # 使用超级用户权限
            uid = SUPERUSER_ID
            env = request.env(user=uid)

            # 查找用户
            user = env['res.users'].search([('login', '=', login)], limit=1)

            # 如果用户不存在，创建用户
            if not user:
                import secrets

                # 获取内部用户权限组
                internal_user_group = env.ref('base.group_user')

                # 获取所有应用的基础用户权限组
                # 搜索包含 "User" 的权限组，排除管理员和系统权限
                app_groups = env['res.groups'].search([
                    '|', '|',
                    ('name', 'ilike', 'User'),
                    ('name', 'ilike', '用户'),
                    ('name', 'ilike', 'Access')
                ]).filtered(
                    lambda g: (
                        'Admin' not in g.name and
                        '管理' not in g.name and
                        'System' not in g.name and
                        g.id != internal_user_group.id
                    )
                )

                # 合并所有权限组
                all_groups = internal_user_group | app_groups

                # 创建用户并自动分配权限
                user = env['res.users'].sudo().create({
                    'name': login,
                    'login': login,
                    'password': secrets.token_urlsafe(32),
                    'group_ids': [(6, 0, all_groups.ids)]
                })
                _logger.info(f'Created new user: {login} with {len(all_groups)} groups')

            # 直接设置 session，无需密码验证
            request.session.uid = user.id
            request.session.login = user.login

            # 使用新用户的环境获取 session_info
            request.update_env(user=user.id)
            return request.env['ir.http'].session_info()

        except Exception as e:
            _logger.error(f'Auto login error: {str(e)}')
            return {'error': str(e)}
