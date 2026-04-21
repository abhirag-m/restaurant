from odoo import models, fields, api
import requests
import datetime
from dateutil.relativedelta import relativedelta
import logging

_logger = logging.getLogger(__name__)


class ResCompany(models.Model):
    _inherit = "res.company"

    currency_interval_period = fields.Selection(
        [
            ("manually", "Manually"),
            ("daily", "Daily"),
            ("weekly", "Weekly"),
            ("monthly", "Monthly"),
        ],
        default="manually",
        string="Interval Periodsss",
    )
    curr_next_execution_date = fields.Date(string="Next Execution Date")

    def update_currency_rates(self):
        currency = self.env["res.currency"]
        currency_rate = self.env["res.currency.rate"]
        all_currencies = currency.search([("active", "=", True)])

        today = fields.Date.today()
        for company in self:
            curr1 = company.currency_id  # AED

            # One API call fetches ALL rates at once
            all_rates = self.get_all_rates(curr1.name)
            if not all_rates:
                _logger.error("Currency rate fetch failed for base %s", curr1.name)
                continue

            for curr2 in all_currencies:
                if curr2.id == curr1.id:
                    continue

                rate = all_rates.get(curr2.name.upper())
                if rate is None:
                    _logger.warning("No rate found for %s", curr2.name)
                    continue

                already_exists = currency_rate.search([
                    ("name", "=", today),
                    ("currency_id", "=", curr2.id),
                    ("company_id", "=", company.id),
                ], limit=1)

                if already_exists:
                    already_exists.rate = rate
                else:
                    currency_rate.create({
                        "name": today,
                        "currency_id": curr2.id,
                        "rate": rate,
                        "company_id": company.id,
                    })

                _logger.info("Rate updated: 1 %s = %s %s", curr1.name, rate, curr2.name)

        return True

    def get_all_rates(self, base_currency):
        """
        Fetch all rates from open.er-api.com — free, no API key, supports AED.
        Returns dict {"USD": 0.2722, "EUR": 0.2341, ...} or None on failure.
        """
        try:
            url = f"https://open.er-api.com/v6/latest/{base_currency}"
            resp = requests.get(url, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("result") == "success":
                    rates = data.get("rates", {})
                    rates.pop(base_currency, None)
                    _logger.info("Fetched %d rates from open.er-api.com", len(rates))
                    return rates
                else:
                    _logger.warning("open.er-api.com error: %s", data)
        except Exception as e:
            _logger.error("open.er-api.com fetch failed: %s", e)
        return None

    # Keep old method signatures so existing views/cron still work
    def get_today_rate(self, curr1, curr2):
        rates = self.get_all_rates(curr1)
        if rates:
            return rates.get(curr2.upper(), "Not found")
        return "Not found"

    def get_rate(self, curr1, curr2, date):
        return self.get_today_rate(curr1, curr2)

    @api.model
    def run_update_currency(self):
        records = self.search([("curr_next_execution_date", "<=", fields.Date.today())])
        to_update = self.env["res.company"]
        interval_mapping = {
            "daily": relativedelta(days=+1),
            "weekly": relativedelta(weeks=+1),
            "monthly": relativedelta(months=+1),
        }
        for record in records:
            next_update = interval_mapping.get(record.currency_interval_period)
            if next_update:
                record.curr_next_execution_date = datetime.date.today() + next_update
                to_update |= record
            else:
                record.curr_next_execution_date = False
        if to_update:
            to_update.update_currency_rates()
