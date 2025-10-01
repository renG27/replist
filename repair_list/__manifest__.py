{
    'name': 'Repair List Templates',
    'version': '1.0',
    'summary': 'Create reusable templates for complex repair jobs.',
    'author': 'Your Company Name',
    'category': 'Inventory/Inventory',
    'depends': [
        'base',
        'product',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/repair_list_view.xml',
    ],
    'installable': True,
    'application': True,
}