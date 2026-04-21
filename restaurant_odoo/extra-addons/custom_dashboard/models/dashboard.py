# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta


class CustomDashboard(models.TransientModel):
    _name = 'custom.dashboard'
    _description = 'Professional Dashboard'

    @api.model
    def get_dashboard_data(self, period='month'):
        today = date.today()
        if period == 'day':
            date_from = today
            date_to = today
        elif period == 'year':
            date_from = today.replace(month=1, day=1)
            date_to = today.replace(month=12, day=31)
        else:
            date_from = today.replace(day=1)
            date_to = today

        last_month_start = date_from - relativedelta(months=1)
        last_month_end = date_from - timedelta(days=1)
        first_day_year = today.replace(month=1, day=1)

        return {
            'user_name': self.env.user.name,
            'date_from': date_from.strftime('%Y-%m-%d'),
            'date_to': date_to.strftime('%Y-%m-%d'),
            'period': period,
            'sales': self._get_sales_data(date_from, date_to, last_month_start, last_month_end, first_day_year),
            'purchase': self._get_purchase_data(date_from, date_to),
            'inventory': self._get_inventory_data(),
            'accounting': self._get_accounting_data(date_from, date_to),
            'hr': self._get_hr_data(),
            'crm': self._get_crm_data(date_from, date_to),
            'activity': self._get_recent_activity(date_from, date_to),
            'charts': self._get_chart_data(today, period),
        }

    @api.model
    def get_dashboard_data_by_dates(self, date_from, date_to, period='month'):
        date_from = datetime.strptime(date_from, '%Y-%m-%d').date()
        date_to = datetime.strptime(date_to, '%Y-%m-%d').date()

        today = date.today()
        last_month_start = date_from - relativedelta(months=1)
        last_month_end = date_from - timedelta(days=1)
        first_day_year = today.replace(month=1, day=1)

        return {
            'user_name': self.env.user.name,
            'date_from': str(date_from),
            'date_to': str(date_to),
            'sales': self._get_sales_data(date_from, date_to, last_month_start, last_month_end, first_day_year),
            'purchase': self._get_purchase_data(date_from, date_to),
            'inventory': self._get_inventory_data(),
            'accounting': self._get_accounting_data(date_from, date_to),
            'hr': self._get_hr_data(),
            'crm': self._get_crm_data(date_from, date_to),
            'activity': self._get_recent_activity(date_from, date_to),
            'charts': self._get_chart_data(today, period),
        }

    def _get_sales_data(self, date_from, date_to, last_month_start, last_month_end, first_day_year):
        AccountMove = self.env['account.move']

        domain_base = [
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('payment_state', 'in', ['paid', 'partial']),
            ('company_id', 'in', self.env.companies.ids),
        ]

        this_month_invoices = AccountMove.search(domain_base + [
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])
        this_month_sales = sum(this_month_invoices.mapped('amount_untaxed'))

        last_month_invoices = AccountMove.search(domain_base + [
            ('invoice_date', '>=', last_month_start),
            ('invoice_date', '<=', last_month_end),
        ])
        last_month_sales = sum(last_month_invoices.mapped('amount_untaxed'))

        ytd_invoices = AccountMove.search(domain_base + [
            ('invoice_date', '>=', first_day_year),
            ('invoice_date', '<=', date_to),
        ])
        ytd_sales = sum(ytd_invoices.mapped('amount_untaxed'))

        draft_invoices = AccountMove.search_count([
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'draft'),
        ])

        confirmed_invoices = AccountMove.search_count(domain_base + [
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])

        sale_returns = AccountMove.search([
            ('move_type', '=', 'out_refund'),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
            ('company_id', 'in', self.env.companies.ids),
        ])
        total_sale_return = sum(sale_returns.mapped('amount_untaxed'))
        sale_returns_count = len(sale_returns)
        revenue = round(this_month_sales - total_sale_return, 2)

        growth = 0
        if last_month_sales > 0:
            growth = round(((this_month_sales - last_month_sales) / last_month_sales) * 100, 1)

        return {
            'this_month_sales': round(this_month_sales, 2),
            'last_month_sales': round(last_month_sales, 2),
            'ytd_sales': round(ytd_sales, 2),
            'draft_invoices': draft_invoices,
            'confirmed_invoices': confirmed_invoices,
            'sale_returns_count': sale_returns_count,
            'growth': growth,
            'revenue': revenue,
        }


    def _get_purchase_data(self, date_from, date_to):
        if 'account.move' not in self.env:
            return {'this_month_total': 0, 'pending_bill': 0, 'approved_po': 0, 'bills_to_pay': 0}
        AccountMove = self.env['account.move']

        this_month_po = AccountMove.search([
            ('move_type', '=', 'in_invoice'),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])
        po_total = sum(this_month_po.mapped('amount_total'))

        pending_bill = AccountMove.search_count([
            ('move_type', '=', 'in_invoice'),
            ('state', '=', 'draft'),
        ])
        approved_po = len(this_month_po)

        bills_to_pay = AccountMove.search_count([
            ('move_type', '=', 'in_invoice'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('state', '=', 'posted'),
        ])

        return {
            'this_month_total': round(po_total, 2),
            'pending_bill': pending_bill,
            'approved_po': approved_po,
            'bills_to_pay': bills_to_pay,
        }

    def _get_inventory_data(self):
        if 'stock.quant' not in self.env:
            return {'total_products': 0, 'low_stock': 0, 'out_of_stock': 0, 'stock_value': 0}

        Product = self.env['product.product']
        StockQuant = self.env['stock.quant']

        total_products = Product.search_count([('type', '=', 'consu')])

        quants = StockQuant.search([('location_id.usage', '=', 'internal')])
        stock_value = sum(q.quantity * q.product_id.standard_price for q in quants)

        out_of_stock = 0
        low_stock_products = 0
        try:
            out_of_stock = Product.search_count([
                ('type', '=', 'consu'),
                ('qty_available', '<=', 0),
            ])
            low_stock_products = Product.search_count([
                ('type', '=', 'consu'),
                ('qty_available', '>', 0),
                ('qty_available', '<=', 5),
            ])
        except Exception:
            pass

        return {
            'total_products': total_products,
            'low_stock': low_stock_products,
            'out_of_stock': out_of_stock,
            'stock_value': round(stock_value, 2),
        }

    def _get_accounting_data(self, date_from, date_to):
        if 'account.move' not in self.env:
            return {'total_receivable': 0, 'total_payable': 0, 'overdue_invoices': 0, 'month_invoiced': 0}
        AccountMove = self.env['account.move']

        receivables = AccountMove.search([
            ('move_type', '=', 'out_invoice'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])
        total_receivable = sum(receivables.mapped('amount_residual'))

        payables = AccountMove.search([
            ('move_type', '=', 'in_invoice'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])
        total_payable = sum(payables.mapped('amount_residual'))

        overdue = AccountMove.search_count([
            ('move_type', '=', 'out_invoice'),
            ('payment_state', 'in', ['not_paid', 'partial']),
            ('state', '=', 'posted'),
            ('invoice_date_due', '<', date_to),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])

        month_invoiced = AccountMove.search([
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])
        month_invoiced_total = sum(month_invoiced.mapped('amount_total'))

        # Sale Returns (credit notes)
        sale_returns = AccountMove.search([
            ('move_type', '=', 'out_refund'),
            ('state', '=', 'posted'),
            ('invoice_date', '>=', date_from),
            ('invoice_date', '<=', date_to),
        ])
        total_sale_return = sum(sale_returns.mapped('amount_untaxed'))
        sale_return_count = len(sale_returns)

        return {
            'total_receivable': round(total_receivable, 2),
            'total_sale_return': round(total_sale_return, 2),
            'total_payable': round(total_payable, 2),
            'overdue_invoices': overdue,
            'month_invoiced': round(month_invoiced_total, 2),
            'sale_return_count': sale_return_count,
        }

    def _get_hr_data(self):
        if 'hr.employee' not in self.env:
            return {'total_employees': 0, 'on_leave': 0, 'new_this_month': 0}
        Employee = self.env['hr.employee']

        total_employees = Employee.search_count([('active', '=', True)])
        on_leave_today = 0

        if 'hr.leave' in self.env:
            try:
                on_leave_today = self.env['hr.leave'].search_count([
                    ('state', '=', 'validate'),
                    ('date_from', '<=', fields.Datetime.now()),
                    ('date_to', '>=', fields.Datetime.now()),
                ])
            except Exception:
                pass

        new_this_month = Employee.search_count([
            ('active', '=', True),
            ('create_date', '>=', date.today().replace(day=1)),
        ])

        return {
            'total_employees': total_employees,
            'on_leave': on_leave_today,
            'new_this_month': new_this_month,
        }

    def _get_crm_data(self, date_from, date_to):
        if 'crm.lead' not in self.env:
            return {'total_leads': 0, 'total_opportunities': 0, 'won_this_month': 0, 'pipeline_value': 0}

        Lead = self.env['crm.lead']

        total_leads = Lead.search_count([('active', '=', True), ('type', '=', 'lead')])
        total_opps = Lead.search_count([('active', '=', True), ('type', '=', 'opportunity')])
        won_this_month = Lead.search_count([
            ('active', '=', True),
            ('stage_id.is_won', '=', True),
            ('date_closed', '>=', date_from),
            ('date_closed', '<=', date_to),
        ])

        opportunities = Lead.search([('active', '=', True), ('type', '=', 'opportunity')])
        pipeline_value = sum(opportunities.mapped('expected_revenue'))

        return {
            'total_leads': total_leads,
            'total_opportunities': total_opps,
            'won_this_month': won_this_month,
            'pipeline_value': round(pipeline_value, 2),
        }

    def _get_recent_activity(self, date_from=None, date_to=None):
        activities = []

        domain = [
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
        ]

        if date_from and date_to:
            domain += [
                ('invoice_date', '>=', date_from),
                ('invoice_date', '<=', date_to),
            ]

        invoices = self.env['account.move'].search(domain)

        customer_data = {}
        for inv in invoices:
            partner = inv.partner_id
            if partner.id not in customer_data:
                customer_data[partner.id] = {
                    'name': partner.name or 'Unknown',
                    'count': 0,
                    'total': 0.0,
                }
            customer_data[partner.id]['count'] += 1
            customer_data[partner.id]['total'] += inv.amount_total

        # Sort by count descending
        sorted_customers = sorted(
            customer_data.values(),
            key=lambda x: x['count'],
            reverse=True
        )[:10]

        activities = []
        for c in sorted_customers:
            activities.append({
                'type': 'invoice',
                'icon': 'fa-user',
                'title': c['name'],
                'subtitle': f"{c['count']} Invoices",
                'amount': c['total'],
                'date': '',
                'state': '',
            })
        return activities

    def _get_chart_data(self, today, period):
        chart_data = []
        AccountMove = self.env['account.move']
        company_ids = self.env.companies.ids

        if period == 'day':
            # Last 12 days
            for i in range(11, -1, -1):
                day_start = today - timedelta(days=i)
                invoices = AccountMove.search([
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted'),
                    ('company_id', 'in', company_ids),
                    ('invoice_date', '=', day_start),
                ])
                total = sum(invoices.mapped('amount_untaxed'))
                chart_data.append({
                    'label': day_start.strftime('%d %b'),
                    'total': round(total, 2),
                    'count': len(invoices),
                })
        elif period == 'year':
            # Last 5 years
            for i in range(4, -1, -1):
                year_start = today.replace(month=1, day=1) - relativedelta(years=i)
                year_end = year_start.replace(month=12, day=31)
                invoices = AccountMove.search([
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted'),
                    ('company_id', 'in', company_ids),
                    ('invoice_date', '>=', year_start),
                    ('invoice_date', '<=', year_end),
                ])
                total = sum(invoices.mapped('amount_untaxed'))
                chart_data.append({
                    'label': year_start.strftime('%Y'),
                    'total': round(total, 2),
                    'count': len(invoices),
                })
        else:
            # Default: Last 6 months
            for i in range(5, -1, -1):
                month_date = today - relativedelta(months=i)
                month_start = month_date.replace(day=1)
                month_end = (month_start + relativedelta(months=1)) - timedelta(days=1)
                if i == 0:
                    month_end = today

                invoices = AccountMove.search([
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted'),
                    ('company_id', 'in', company_ids),
                    ('invoice_date', '>=', month_start),
                    ('invoice_date', '<=', month_end),
                ])
                total = sum(invoices.mapped('amount_untaxed'))
                chart_data.append({
                    'label': month_start.strftime('%b %Y'),
                    'total': round(total, 2),
                    'count': len(invoices),
                })

        return {'monthly_sales': chart_data}