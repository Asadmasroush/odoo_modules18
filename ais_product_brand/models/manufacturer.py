# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class ProductManufacturer(models.Model):
    """Model to manage product manufacturers/brands"""
    
    _name = 'product.manufacturer'
    _description = 'Product Manufacturer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, name'
    _rec_name = 'name'

    name = fields.Char(
        string='Brand Name',
        required=True,
        tracking=True,
        index=True,
        translate=True,
        help="Enter the name of the brand/manufacturer"
    )

    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help="Determine the display order"
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        tracking=True,
        help="Set to false to hide the brand without deleting it"
    )
    
    description = fields.Text(
        string='Description',
        translate=True,
        help="Additional information about the brand"
    )
    
    logo = fields.Image(
        string='Brand Logo',
        max_width=128,
        max_height=128,
        help="Upload brand logo (max 128x128)", attachment=True
    )
    
    website_url = fields.Char(
        string='Website',
        help="Brand official website URL"
    )
    
    email = fields.Char(
        string='Email',
        help="Brand contact email"
    )
    
    phone = fields.Char(
        string='Phone',
        help="Brand contact phone number"
    )

    product_template_ids = fields.One2many(
        comodel_name='product.template',
        inverse_name='manufacturer_id',
        string='Product Templates',
        readonly=True
    )
    
    product_variant_ids = fields.One2many(
        comodel_name='product.product',
        inverse_name='manufacturer_id',
        string='Product Variants',
        readonly=True
    )
    
    product_count = fields.Integer(
        string='Product Count',
        compute='_compute_product_count',
        store=True
    )
    
    variant_count = fields.Integer(
        string='Variant Count',
        compute='_compute_variant_count',
        store=True
    )
    
    company_id = fields.Many2one(
        comodel_name='res.company',
        string='Company',
        default=lambda self: self.env.company,
        help="Leave empty for all companies"
    )

    notes = fields.Html(
        string='Internal Notes',
        help="Internal notes for team members"
    )
    
    color = fields.Integer(
        string='Color Index',
        help="Color for kanban view"
    )

    _sql_constraints = [
        ('name_company_unique',
         'UNIQUE(name, company_id)',
         'Brand name must be unique per company!')
    ]

    @api.depends('product_template_ids')
    def _compute_product_count(self):
        """Compute total number of product templates"""
        for record in self:
            record.product_count = len(record.product_template_ids)

    @api.depends('product_variant_ids')
    def _compute_variant_count(self):
        """Compute total number of product variants"""
        for record in self:
            record.variant_count = len(record.product_variant_ids)

    @api.constrains('name')
    def _check_name(self):
        """Validate brand name"""
        for record in self:
            if record.name and len(record.name.strip()) < 2:
                raise ValidationError(_('Brand name must be at least 2 characters long.'))

    def action_view_products(self):
        """Action to view all products of this brand"""
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("stock.product_template_action_product")
        action['domain'] = [('manufacturer_id', '=', self.id)]
        action['context'] = {
            'default_manufacturer_id': self.id,
            'search_default_manufacturer_id': self.id,
        }
        return action

    def action_view_variants(self):
        """Action to view all product variants of this brand"""
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("product.product_variant_action")
        action['domain'] = [('manufacturer_id', '=', self.id)]
        action['context'] = {
            'default_manufacturer_id': self.id,
            'search_default_manufacturer_id': self.id,
        }
        return action

    def name_get(self):
        """Custom name display"""
        result = []
        for record in self:
            name = record.name
            if record.company_id:
                name = f"{name} ({record.company_id.name})"
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(self, name='', domain=None, operator='ilike', limit=None, order=None):
        """Enhanced name search"""
        domain = domain or []
        if name:
            domain = ['|', ('name', operator, name), ('website_url', operator, name)] + domain
        return self._search(domain, limit=limit, order=order)
