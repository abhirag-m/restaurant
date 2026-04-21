{
    'name': 'Odoo Custom UI',
    'version': '18.0.1.0.0',
    'category': 'Hidden/Tools',
    'summary': 'Professional UI modernization and theme manager for Odoo 18',
    'description': """
        Odoo Custom UI
        ==============
        Provides global UI modernization, theme control, and interface customization.
        
        Features:
        - Theme switching (Light/Dark style)
        - Customizable primary/secondary/accent colors
        - Rounded components and shadows
        - Dynamic CSS variables integration
    """,
    'author': 'Antigravity',
    'depends': ['base', 'web'],
    'data': [
        'views/ui_settings_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'odoo-custom-ui/static/src/scss/variables.scss',
            'odoo-custom-ui/static/src/scss/layout.scss',
            'odoo-custom-ui/static/src/scss/components.scss',
            'odoo-custom-ui/static/src/js/theme_switcher.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
