# -*- coding: utf-8 -*-
{
    'name': 'Custom Auto Login',
    'version': '1.0',
    'category': 'Authentication',
    'summary': '单点登录：自动创建用户并登录',
    'description': """
        单点登录模块
        - 自动创建用户（如果不存在）
        - 无需密码直接登录
        - 新用户拥有基础权限（只能看自己的数据）
    """,
    'author': 'Custom',
    'depends': ['base', 'web'],
    'data': [],
    'installable': True,
    'application': False,
    'auto_install': False,
}
