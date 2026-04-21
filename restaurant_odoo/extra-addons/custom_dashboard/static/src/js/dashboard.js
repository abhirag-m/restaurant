/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onMounted, onWillUnmount } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

class CustomDashboard extends Component {
    static template = "custom_dashboard.Dashboard";
    static props = ["*"];

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.company = useService("company");

        const currentYear = new Date().getFullYear();

        this.state = useState({
            loading: true,
            greeting: "",
            userName: "",
            currentDate: "",
            lastUpdated: "",
            filterPeriod: 'month',
            dateFrom: '',
            dateTo: '',
            showYearPicker: false,
            showMonthPicker: false,
            selectedYear: '',
            selectedMonth: '',
            selectedDay: '',
            dayLabel: '',
            monthLabel: '',
            yearLabel: '',
            chartView: 'revenue',
            // Year picker list
            yearList: Array.from({ length: 7 }, (_, i) => currentYear - 5 + i),
            // Month-year picker state
            pickerMonth: String(new Date().getMonth() + 1).padStart(2, '0'),
            pickerYear: currentYear,
            pickerMonthOffset: 0,
            pickerYearOffset: 0,
            visibleMonths: [],
            visibleYears: [],
            monthList: Array.from({ length: 12 }, (_, i) => ({
                value: String(i + 1).padStart(2, '0'),
                short: new Date(2000, i, 1).toLocaleString('en-AE', { month: 'short' }),
            })),
            data: this._getEmptyData(),
        });

        this.chartInstance = null;
        this.refreshInterval = null;

        onMounted(async () => {
            this._setGreetingAndDate();
            await this.loadDashboard();
            this.refreshInterval = setInterval(() => this.loadDashboard(), 300000);
        });

        onWillUnmount(() => {
            if (this.refreshInterval) clearInterval(this.refreshInterval);
            if (this.chartInstance) this.chartInstance.destroy();
        });
    }

    _getEmptyData() {
        return {
            sales: {
                this_month_sales: 0,
                last_month_sales: 0,
                ytd_sales: 0,
                draft_invoices: 0,
                confirmed_invoices: 0,
                sale_returns_count: 0,
                growth: 0,
                revenue: 0,
            },
            purchase: {
                this_month_total: 0,
                pending_po: 0,
                approved_po: 0,
                bills_to_pay: 0,
                pending_bill: 0,
            },
            inventory: {
                total_products: 0,
                low_stock: 0,
                out_of_stock: 0,
                stock_value: 0,
            },
            accounting: {
                total_receivable: 0,
                total_payable: 0,
                overdue_invoices: 0,
                total_sale_return: 0,
                sale_return_count: 0,
                month_invoiced: 0,
            },
            hr: {
                total_employees: 0,
                on_leave: 0,
                new_this_month: 0,
            },
            crm: {
                total_leads: 0,
                total_opportunities: 0,
                won_this_month: 0,
                pipeline_value: 0,
            },
            activity: [],
            charts: { monthly_sales: [] },
        };
    }

    _setGreetingAndDate() {
        const hour = new Date().getHours();
        if (hour < 12) this.state.greeting = "Good Morning,";
        else if (hour < 17) this.state.greeting = "Good Afternoon,";
        else this.state.greeting = "Good Evening,";

        const now = new Date();
        this.state.currentDate = now.toLocaleDateString("en-AE", {
            weekday: "long",
            year: "numeric",
            month: "long",
            day: "numeric",
        });
    }

    // =============================================
    // PICKER METHODS
    // =============================================

    triggerPicker(inputId) {
        this.state.showYearPicker = false;
        this.state.showMonthPicker = false;
        const input = document.getElementById(inputId);
        if (input) input.showPicker();
    }

    toggleMonthPicker() {
        this.state.showMonthPicker = !this.state.showMonthPicker;
        this.state.showYearPicker = false;
        if (this.state.showMonthPicker) {
            // Initialize picker to current selection or today
            this.state.pickerMonth = this.state.selectedMonth || String(new Date().getMonth() + 1).padStart(2, '0');
            this.state.pickerYear = this.state.selectedYear ? parseInt(this.state.selectedYear) : new Date().getFullYear();
            this.state.pickerMonthOffset = 0;
            this.state.pickerYearOffset = 0;
            this._updateVisibleItems();
        }
    }

    toggleYearPicker() {
        this.state.showYearPicker = !this.state.showYearPicker;
        this.state.showMonthPicker = false;
    }

    _updateVisibleItems() {
        const allMonths = Array.from({ length: 12 }, (_, i) => ({
            value: String(i + 1).padStart(2, '0'),
            short: new Date(2000, i, 1).toLocaleString('en-AE', { month: 'short' }),
        }));

        const currentYear = new Date().getFullYear();
        const allYears = Array.from({ length: 20 }, (_, i) => currentYear - 5 + i);

        // Center 5 items around current selection
        const mIdx = allMonths.findIndex(m => m.value === this.state.pickerMonth);
        const yIdx = allYears.findIndex(y => y === this.state.pickerYear);

        const mStart = Math.max(0, Math.min(mIdx + this.state.pickerMonthOffset - 2, allMonths.length - 5));
        const yStart = Math.max(0, Math.min(yIdx + this.state.pickerYearOffset - 2, allYears.length - 5));

        this.state.visibleMonths = allMonths.slice(mStart, mStart + 5);
        this.state.visibleYears = allYears.slice(yStart, yStart + 5);
    }

    prevMonth() {
        this.state.pickerMonthOffset -= 1;
        this._updateVisibleItems();
    }

    nextMonth() {
        this.state.pickerMonthOffset += 1;
        this._updateVisibleItems();
    }

    prevPickerYear() {
        this.state.pickerYearOffset -= 1;
        this._updateVisibleItems();
    }

    nextPickerYear() {
        this.state.pickerYearOffset += 1;
        this._updateVisibleItems();
    }

    selectPickerMonth(value) {
        this.state.pickerMonth = value;
//        this._applyMonthYearSelection();
    }

    selectPickerYear(year) {
        this.state.pickerYear = year;
//        this._applyMonthYearSelection();
    }

    _applyMonthYearSelection() {
        const month = parseInt(this.state.pickerMonth);
        const year = this.state.pickerYear;

        this.state.filterPeriod = 'month';
        this.state.showMonthPicker = false;

        // Mutually exclusive: clear others
        this.state.selectedDay = '';
        this.state.dayLabel = '';
        this.state.selectedYear = year;
        this.state.yearLabel = '';
        this.state.selectedMonth = String(month).padStart(2, '0');
        this.state.monthLabel = new Date(year, month - 1, 1).toLocaleDateString('en-AE', {
            month: 'short', year: 'numeric'
        });

        const lastDay = new Date(year, month, 0).getDate();
        this.loadDashboardWithDates(
            `${year}-${String(month).padStart(2, '0')}-01`,
            `${year}-${String(month).padStart(2, '0')}-${String(lastDay).padStart(2, '0')}`
        );
    }

    // =============================================
    // DAY / YEAR PICKERS
    // =============================================

    onDayPicked(e) {
        const val = e.target.value;
        if (!val) return;
        const [y, m, d] = val.split('-');

        this.state.filterPeriod = 'day';
        this.state.selectedMonth = '';
        this.state.monthLabel = '';
        this.state.selectedYear = '';
        this.state.yearLabel = '';
        this.state.selectedDay = val;

        const date = new Date(parseInt(y), parseInt(m) - 1, parseInt(d));
        this.state.dayLabel = date.toLocaleDateString('en-AE', {
            day: '2-digit', month: 'short', year: 'numeric'
        });

        this.loadDashboardWithDates(val, val);
    }

    onYearPicked(y) {
        this.state.filterPeriod = 'year';
        this.state.showYearPicker = false;
        this.state.selectedDay = '';
        this.state.dayLabel = '';
        this.state.selectedMonth = '';
        this.state.monthLabel = '';
        this.state.selectedYear = y;
        this.state.yearLabel = String(y);

        this.loadDashboardWithDates(`${y}-01-01`, `${y}-12-31`);
    }

    clearFilter() {
        this.state.filterPeriod = 'month';
        this.state.selectedYear = '';
        this.state.selectedMonth = '';
        this.state.selectedDay = '';
        this.state.dayLabel = '';
        this.state.monthLabel = '';
        this.state.yearLabel = '';
        this.state.showYearPicker = false;
        this.state.showMonthPicker = false;
        this.loadDashboard();
    }

    // =============================================
    // DASHBOARD LOAD
    // =============================================

    async loadDashboardWithDates(date_from, date_to) {
        this.state.loading = true;
        try {
            const result = await this.orm.call(
                "custom.dashboard",
                "get_dashboard_data_by_dates",
                [date_from, date_to, this.state.filterPeriod || 'month'],
                {}
            );
            this.state.data = result;
            this.state.dateFrom = date_from;
            this.state.dateTo = date_to;
            this.state.userName = result.user_name || "Manager";
            this.state.lastUpdated = new Date().toLocaleTimeString("en-AE", {
                hour: "2-digit",
                minute: "2-digit",
            });
        } catch (error) {
            console.error("Dashboard load error:", error);
            this.notification.add("Failed to load dashboard data", { type: "warning" });
        } finally {
            this.state.loading = false;
            setTimeout(() => this._renderChart(), 200);
        }
    }

    async loadDashboard() {
        this.state.loading = true;
        try {
            const result = await this.orm.call(
                "custom.dashboard",
                "get_dashboard_data",
                [this.state.filterPeriod],
                {}
            );
            this.state.dateFrom = result.date_from;
            this.state.dateTo = result.date_to;
            this.state.data = result;
            this.state.userName = result.user_name || "Manager";
            this.state.lastUpdated = new Date().toLocaleTimeString("en-AE", {
                hour: "2-digit",
                minute: "2-digit",
            });
        } catch (error) {
            console.error("Dashboard load error:", error);
            this.notification.add("Failed to load dashboard data", { type: "warning" });
        } finally {
            this.state.loading = false;
            setTimeout(() => this._renderChart(), 200);
        }
    }

    // =============================================
    // CHART
    // =============================================

    setChartView(view) {
        this.state.chartView = view;
        this._renderChart();
    }

    _renderChart() {
        const canvas = document.getElementById("salesChart");
        if (!canvas) return;

        const monthlyData = this.state.data.charts?.monthly_sales || [];
        if (monthlyData.length === 0) {
            monthlyData.push(
                { label: "Oct 2024", total: 125000, count: 12 },
                { label: "Nov 2024", total: 198000, count: 15 },
                { label: "Dec 2024", total: 245000, count: 18 },
                { label: "Jan 2025", total: 189000, count: 14 },
                { label: "Feb 2025", total: 267000, count: 19 },
                { label: "Mar 2025", total: 312000, count: 22 },
            );
        }

        if (this.chartInstance) {
            this.chartInstance.destroy();
            this.chartInstance = null;
        }

        const labels = monthlyData.map((d) => d.label || d.month);
        const ctx = canvas.getContext("2d");

        const isRevenue = this.state.chartView === 'revenue';
        const dataValues = isRevenue ? monthlyData.map(d => d.total) : monthlyData.map(d => d.count);
        const mainColor = isRevenue ? "#6366f1" : "#10b981";

        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, isRevenue ? "rgba(99, 102, 241, 0.4)" : "rgba(16, 185, 129, 0.4)");
        gradient.addColorStop(1, "rgba(99, 102, 241, 0)");

        this.chartInstance = new Chart(ctx, {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label: isRevenue ? "Revenue" : "Invoices",
                    data: dataValues,
                    borderColor: mainColor,
                    borderWidth: 4,
                    backgroundColor: gradient,
                    fill: true,
                    tension: 0.45,
                    pointBackgroundColor: "#fff",
                    pointBorderColor: mainColor,
                    pointBorderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 8,
                    pointHoverBackgroundColor: mainColor,
                    pointHoverBorderColor: "#fff",
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { intersect: false, mode: "index" },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: "rgba(15, 23, 42, 0.9)",
                        titleColor: "#f8fafc",
                        padding: 12,
                        cornerRadius: 10,
                        callbacks: {
                            label: (ctx) => {
                                const val = ctx.parsed.y;
                                if (isRevenue) return ` Revenue: ${val.toLocaleString("en-AE", { minimumFractionDigits: 2 })} AED`;
                                return ` Invoices: ${val}`;
                            },
                        },
                    },
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: "#94a3b8", font: { size: 11, weight: '500' } },
                    },
                    y: {
                        grid: { color: "rgba(148, 163, 184, 0.05)", drawBorder: false },
                        ticks: {
                            color: "#94a3b8",
                            font: { size: 11 },
                            callback: (val) => {
                                if (!isRevenue) return val;
                                if (val >= 1000000) return (val / 1000000).toFixed(1) + "M";
                                if (val >= 1000) return (val / 1000).toFixed(0) + "K";
                                return val;
                            },
                        },
                    },
                },
            },
        });
    }

    // =============================================
    // FORMAT HELPERS
    // =============================================

    formatAmount(val) {
        const num = parseFloat(val) || 0;
        return num.toLocaleString("en-AE", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        }) + ' AED';
    }

    formatAmountShort(val) {
        const num = parseFloat(val) || 0;
        if (num >= 1000000) return (num / 1000000).toFixed(2) + "M";
        if (num >= 1000) return (num / 1000).toFixed(0) + "K";
        return num.toLocaleString("en-AE", { maximumFractionDigits: 0 });
    }

    formatCount(val) {
        const num = parseInt(val) || 0;
        return num.toLocaleString("en-AE");
    }

    // =============================================
    // NAVIGATION
    // =============================================

    navigateTo(actionXmlId) {
        try {
            this.action.doAction(actionXmlId);
        } catch (e) {
            console.warn("Navigation failed:", actionXmlId);
        }
    }

    navigateToInvoices(domain = []) {
        try {
            this.action.doAction({
                type: 'ir.actions.act_window',
                name: 'Customer Invoices',
                res_model: 'account.move',
                views: [[false, 'list'], [false, 'form']],
                target: 'current',
                domain: domain,
                context: {
                    'default_move_type': 'out_invoice',
                    'allowed_company_ids': this.company.activeCompanyIds,
                    'search_default_group_by_company': 1,
                },
            });
        } catch (e) {
            console.warn("Navigation to invoices failed:", e);
        }
    }

    navigateToRevenue(domain = []) {
        try {
            this.action.doAction({
                type: 'ir.actions.act_window',
                name: 'Revenue',
                res_model: 'account.move',
                views: [[false, 'list'], [false, 'form']],
                target: 'current',
                domain: domain,
                context: {
                    'allowed_company_ids': this.company.activeCompanyIds,
                    'search_default_group_by_company': 1,
                    'search_default_out_invoice': 1,
                    'search_default_out_refund': 1,
                },
            });
        } catch (e) {
            console.warn("Navigation to revenue failed:", e);
        }
    }
}

registry.category("actions").add("custom_dashboard", CustomDashboard);