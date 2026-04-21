from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # Theme Settings
    ui_primary_color = fields.Char(string="Primary Color", config_parameter='odoo_custom_ui.primary_color', default='#7e22ce')
    ui_secondary_color = fields.Char(string="Secondary Color", config_parameter='odoo_custom_ui.secondary_color', default='#f3f4f6')
    ui_accent_color = fields.Char(string="Accent Color", config_parameter='odoo_custom_ui.accent_color', default='#10b981')
    ui_hover_color = fields.Char(string="Global Hover Color", config_parameter='odoo_custom_ui.hover_color', default='#4b5563')
    ui_input_style = fields.Selection([
        ('bordered', 'Bordered'),
        ('underlined', 'Underlined'),
        ('non-bordered', 'Non-Bordered'),
        ('rounded', 'Rounded'),
    ], string="Input Style", config_parameter='odoo_custom_ui.input_style', default='bordered')
    ui_background_style = fields.Selection([
        ('light', 'Light Mode'),
        ('dark', 'Dark Mode'),
        ('mixed', 'Mixed Mode')
    ], string="Background Style", config_parameter='odoo_custom_ui.background_style', default='light')
    
    # Layout Control
    ui_border_radius = fields.Char(string="Border Radius", config_parameter='odoo_custom_ui.border_radius', default='8px')
    ui_card_shadow = fields.Char(string="Card Shadow", config_parameter='odoo_custom_ui.card_shadow', default='0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)')
    ui_font_family = fields.Selection([
        ('Inter, Roboto, sans-serif', 'Inter (Default)'),
        ('Roboto, sans-serif', 'Roboto'),
        ('Open Sans, sans-serif', 'Open Sans'),
        ('Montserrat, sans-serif', 'Montserrat'),
        ('Poppins, sans-serif', 'Poppins'),
        ('Lato, sans-serif', 'Lato'),
        ('Ubuntu, sans-serif', 'Ubuntu')
    ], string="Font Family", config_parameter='odoo_custom_ui.font_family', default='Inter, Roboto, sans-serif')
    
    # Layout Modes
    ui_sidebar_mode = fields.Selection([
        ('default', 'Default'),
        ('compact', 'Compact'),
        ('hidden', 'Hidden')
    ], string="Sidebar Mode", config_parameter='odoo_custom_ui.sidebar_mode', default='default')
    
    ui_header_mode = fields.Selection([
        ('default', 'Default'),
        ('floating', 'Floating'),
        ('compact', 'Compact')
    ], string="Header Mode", config_parameter='odoo_custom_ui.header_mode', default='default')
    
    ui_button_style = fields.Selection([
        ('solid', 'Solid'),
        ('outline', 'Outline'),
        ('soft', 'Soft')
    ], string="Button Style", config_parameter='odoo_custom_ui.button_style', default='solid')

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        # We can trigger a UI refresh bus event here if needed later.
