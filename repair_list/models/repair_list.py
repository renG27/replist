from odoo import models, fields, api

class RepairList(models.Model):
    _name = 'repair.list'
    _description = 'Repair List Template'

    name = fields.Char(string='Template Name', required=True)
    line_ids = fields.One2many('repair.list.line', 'repair_list_id', string='Repair Lines')

    @api.model
    def create(self, vals):
        record = super(RepairList, self).create(vals)
        # Panggil method untuk membuat produk setelah record utama dibuat
        record.line_ids._create_or_find_product()
        return record

    def write(self, vals):
        res = super(RepairList, self).write(vals)
        # Panggil method jika ada perubahan pada baris-barisnya
        if 'line_ids' in vals:
            self.line_ids._create_or_find_product()
        return res