from odoo import models, fields, api
from odoo.exceptions import UserError

class RepairListLine(models.Model):
    _name = 'repair.list.line'
    _description = 'Repair List Template Line'

    repair_list_id = fields.Many2one('repair.list', string='Repair List', ondelete='cascade')
    
    existing_product_id = fields.Many2one(
        'product.product', 
        string='Existing Product',
        help="Pilih produk yang sudah ada untuk mengisi data di bawah secara otomatis."
    )
    
    product_ref = fields.Char(string='Internal Reference', required=True, copy=False)
    product_name = fields.Char(string='Product Name', required=True)
    
    # --- PERBAIKAN 1: Dibuat Opsional (required=True dihapus) ---
    name = fields.Text(string='Sales Description')
    
    product_type = fields.Selection(
        [('service', 'Service'), ('consu', 'Consumable'), ('product', 'Storable Product')],
        string='Product Type', required=True
    )
    
    invoice_policy_goods = fields.Selection(
        [('order', 'Ordered quantities'), ('delivery', 'Delivered quantities')],
        string='Inv Policy (Goods)'
    )
    service_policy = fields.Selection(
        [
            ('ordered_prepaid', 'Prepaid/Fixed Price'),
            ('delivered_timesheet', 'Based on Timesheets'),
            ('delivered_milestones', 'Based on Milestones'),
            ('delivered_manual', 'Based on Delivered Quantity (Manual)')
        ],
        string='Inv Policy (Service)'
    )
    
    service_tracking = fields.Selection(
        [
            ('no', 'Nothing'),
            ('task_global_project', 'Task'),
            ('task_in_project', 'Project & Task'),
            ('project_only', 'Project')
        ],
        string='Create on Order'
    )
    
    price_unit = fields.Float(string='Unit Price', help="Jika 0, harga yang ada tidak akan diubah saat update.")
    quantity = fields.Float(string='Quantity', default=1.0)
    uom_id = fields.Many2one('uom.uom', string='UoM', required=True)
    
    product_id = fields.Many2one('product.product', readonly=True, string="Generated Product")
    parent_task_tag = fields.Char(string='Parent Task Tag')

    # --- PERBAIKAN 2: LOGIKA DEFAULT OTOMATIS ---
    @api.model
    def create(self, vals):
        # Jika 'name' kosong tapi 'product_name' ada, salin nilainya
        if not vals.get('name') and vals.get('product_name'):
            vals['name'] = vals['product_name']
        return super(RepairListLine, self).create(vals)

    def write(self, vals):
        # Jika 'name' akan dikosongkan, gunakan 'product_name' sebagai gantinya
        if 'name' in vals and not vals.get('name'):
            vals['name'] = vals.get('product_name', self.product_name)
        # Jika 'product_name' berubah dan 'name' kosong, update 'name' juga
        elif 'product_name' in vals and not self.name:
            vals['name'] = vals['product_name']
        return super(RepairListLine, self).write(vals)
    # -----------------------------------------------

    @api.onchange('existing_product_id')
    def _onchange_existing_product_id(self):
        if not self.existing_product_id:
            return
        product = self.existing_product_id
        self.product_name = product.name
        self.product_ref = product.default_code
        self.product_type = product.type
        self.price_unit = product.list_price
        self.uom_id = product.uom_id.id
        self.name = product.description_sale or product.name # Gunakan nama produk jika deskripsi kosong
        if product.type == 'service':
            self.service_policy = product.service_policy
            self.service_tracking = product.service_tracking
            self.invoice_policy_goods = False
        else:
            self.invoice_policy_goods = product.invoice_policy
            self.service_policy = False
            self.service_tracking = False

    def _create_or_find_product(self):
        Product = self.env['product.product']
        for line in self:
            if not line.product_ref:
                raise UserError("Internal Reference harus diisi untuk semua baris.")
            product = Product.search([('default_code', '=', line.product_ref)], limit=1)
            vals = {
                'name': line.product_name,
                'default_code': line.product_ref,
                'description_sale': line.name,
                'type': line.product_type,
                'uom_id': line.uom_id.id,
                'uom_po_id': line.uom_id.id,
                'sale_ok': True,
                'purchase_ok': False,
            }
            if line.product_type == 'service':
                vals['service_policy'] = line.service_policy
                vals['service_tracking'] = line.service_tracking
            else:
                vals['invoice_policy'] = line.invoice_policy_goods
            if product:
                if line.price_unit > 0:
                    vals['list_price'] = line.price_unit
                product.write(vals)
            else:
                vals['list_price'] = line.price_unit
                product = Product.create(vals)
            line.product_id = product.id