# -*- coding: utf-8 -*-
{
    'name': 'Professional Dashboard',
    'version': '18.0.1.0.0',
    'category': 'Productivity',
    'summary': 'Universal Professional Dashboard for UAE Odoo 18 Projects',
    'description': """
        A clean, modern, and professional dashboard that works for any business type.
        Features:
        - Real-time KPI cards with trends
        - Sales, Inventory, Accounting, HR, CRM at a glance
        - Beautiful charts and graphs
        - UAE-ready (AED currency, Arabic RTL support)
        - Fully responsive
    """,
    'author': 'Custom Development',
    'depends': [
        'base',
        'web',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/dashboard_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'custom_dashboard/static/src/xml/dashboard.xml',
            'custom_dashboard/static/src/scss/dashboard.scss',
            'custom_dashboard/static/src/js/dashboard_widgets.js',
            'custom_dashboard/static/src/js/dashboard.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'icon': '/custom_dashboard/static/description/icon.png',
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
