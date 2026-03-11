# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ProductManufacturerWizard(models.TransientModel):
    """
    Wizard for bulk assignment of brands to multiple products.
    Allows users to select products from list view and assign a brand to all of them at once.
    """
    _name = 'product.manufacturer.wizard'
    _description = 'Bulk Assign Brand to Products'

    manufacturer_id = fields.Many2one(
        comodel_name='product.manufacturer',
        string='Brand',
        required=True,
        help='Select the brand to assign to selected products'
    )

    product_count = fields.Integer(
        string='Products Selected',
        compute='_compute_product_count',
        help='Number of products selected for brand assignment'
    )

    @api.depends_context('active_ids')
    def _compute_product_count(self):
        """Calculate the number of products selected"""
        for wizard in self:
            wizard.product_count = len(self.env.context.get('active_ids', []))

    def action_assign_brand(self):
        """
        Assign the selected brand to all selected products.
        This method handles both product.template and product.product records.
        """
        self.ensure_one()
        
        active_ids = self.env.context.get('active_ids', [])
        active_model = self.env.context.get('active_model')
        
        if not active_ids:
            raise UserError(_('No products selected. Please select at least one product.'))
        
        if not self.manufacturer_id:
            raise UserError(_('Please select a brand to assign.'))
        
        # Handle product.template
        if active_model == 'product.template':
            products = self.env['product.template'].browse(active_ids)
            products.write({'manufacturer_id': self.manufacturer_id.id})
            
            message = _(
                'Brand "%s" has been assigned to %d product(s).'
            ) % (self.manufacturer_id.name, len(products))
        
        # Handle product.product (variants)
        elif active_model == 'product.product':
            products = self.env['product.product'].browse(active_ids)
            products.write({'manufacturer_id': self.manufacturer_id.id})
            
            message = _(
                'Brand "%s" has been assigned to %d product variant(s).'
            ) % (self.manufacturer_id.name, len(products))
        
        else:
            raise UserError(_('This wizard can only be used with products.'))
        
        # Return notification
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Success'),
                'message': message,
                'type': 'success',
                'sticky': False,
            }
        }
