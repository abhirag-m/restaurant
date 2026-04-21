from odoo import models


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    def session_info(self):
        result = super(IrHttp, self).session_info()
        
        # Inject custom UI settings into the session info
        # This makes it available immediately to the javascript frontend via session
        config_parameter = self.env['ir.config_parameter'].sudo()
        
        result['odoo_custom_ui'] = {
            'primary_color': config_parameter.get_param('odoo_custom_ui.primary_color', '#7e22ce'),
            'secondary_color': config_parameter.get_param('odoo_custom_ui.secondary_color', '#f3f4f6'),
            'accent_color': config_parameter.get_param('odoo_custom_ui.accent_color', '#10b981'),
            'hover_color': config_parameter.get_param('odoo_custom_ui.hover_color', '#4b5563'),
            'input_style': config_parameter.get_param('odoo_custom_ui.input_style', 'bordered'),
            'background_style': config_parameter.get_param('odoo_custom_ui.background_style', 'light'),
            'border_radius': config_parameter.get_param('odoo_custom_ui.border_radius', '8px'),
            'card_shadow': config_parameter.get_param('odoo_custom_ui.card_shadow', '0 4px 6px -1px rgba(0, 0, 0, 0.1)'),
            'font_family': config_parameter.get_param('odoo_custom_ui.font_family', 'Inter, Roboto, sans-serif'),
            'sidebar_mode': config_parameter.get_param('odoo_custom_ui.sidebar_mode', 'default'),
            'header_mode': config_parameter.get_param('odoo_custom_ui.header_mode', 'default'),
            'button_style': config_parameter.get_param('odoo_custom_ui.button_style', 'solid'),
        }
        
        return result
