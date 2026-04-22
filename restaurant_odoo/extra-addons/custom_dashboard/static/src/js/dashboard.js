/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { loadBundle } from "@web/core/assets";
const { Component, onWillStart, onMounted, useState, useRef, onWillUnmount } = owl;

export class CustomDashboard extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.revenueChartCanvas = useRef("revenueChartCanvas");
        this.chartInstance = null;

        this.state = useState({
            kpiData: {
                revenue: "0 AED",
                orders_count: 0,
                active_tables: 0,
                avg_order: "0 AED",
            },
            recentActivities: [],
            chartData: [],
            chartView: 'revenue',
            liveTime: "",
            isLoading: true,
        });

        onWillStart(async () => {
            // Load Chart.js from Odoo's assets bundle
            await loadBundle("web.chartjs_lib");
            await this._loadDashboardData();
            this._updateLiveInfo();
        });

        onMounted(() => {
            // Give a small delay to ensure the canvas is rendered in the DOM
            setTimeout(() => {
                this._renderChart();
            }, 500);
            this.timer = setInterval(() => this._updateLiveInfo(), 1000);
        });

        onWillUnmount(() => {
            if (this.timer) clearInterval(this.timer);
            if (this.chartInstance) {
                this.chartInstance.destroy();
            }
        });
    }

    _updateLiveInfo() {
        const now = new Date();
        this.state.liveTime = `LIVE — ${now.toLocaleTimeString('en-US', { hour12: false })}`;
    }

    async _loadDashboardData() {
        try {
            const data = await this.orm.call("custom.dashboard", "get_dashboard_data", []);
            if (data) {
                if (data.kpis) {
                    this.state.kpiData = {
                        revenue: data.kpis.revenue || "0 AED",
                        orders_count: data.kpis.orders_count || 0,
                        active_tables: data.kpis.active_tables || 0,
                        avg_order: data.kpis.avg_order || "0 AED",
                    };
                }
                this.state.recentActivities = data.recent_orders || [];
                this.state.chartData = data.chart_data || [];
            }
            this.state.isLoading = false;
        } catch (error) {
            console.error("Error loading dashboard data:", error);
            this.state.isLoading = false;
        }
    }

    _renderChart() {
        if (this.chartInstance) {
            this.chartInstance.destroy();
        }

        const canvas = this.revenueChartCanvas.el;
        if (!canvas) {
            console.error("Canvas element not found for Revenue Chart");
            return;
        }

        const ctx = canvas.getContext("2d");
        const monthlyData = this.state.chartData || [];
        
        // Map labels and values from data
        const labels = monthlyData.length > 0 ? monthlyData.map(d => d.label || d.month || "") : ["10", "12", "14", "16", "18", "20"];
        const dataValues = monthlyData.length > 0 ? monthlyData.map(d => d.total || 0) : [420, 1240, 760, 1120, 2340, 460];
        
        const mainColor = "#00f0b5"; 
        const gridColor = "rgba(255, 255, 255, 0.05)";
        const textColor = "#8caaa5";

        const gradient = ctx.createLinearGradient(0, 0, 0, 250);
        gradient.addColorStop(0, "rgba(0, 240, 181, 0.4)");
        gradient.addColorStop(1, "rgba(0, 240, 181, 0.01)");

        this.chartInstance = new Chart(ctx, {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label: "Revenue",
                    data: dataValues,
                    borderColor: mainColor,
                    borderWidth: 3,
                    backgroundColor: gradient,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: "#0a1e24",
                    pointBorderColor: mainColor,
                    pointBorderWidth: 2,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    pointHoverBackgroundColor: mainColor,
                    pointHoverBorderColor: "#fff",
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: "rgba(6, 18, 22, 0.9)",
                        titleColor: "#fff",
                        bodyColor: "#00f0b5",
                        borderColor: "rgba(0, 240, 181, 0.2)",
                        borderWidth: 1,
                        padding: 12,
                        cornerRadius: 12,
                        titleFont: { family: "'Inter', sans-serif", size: 13 },
                        bodyFont: { family: "'Inter', sans-serif", size: 14, weight: 'bold' }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false, drawBorder: false },
                        ticks: { color: textColor, font: { family: "'Inter', sans-serif", size: 11 } },
                    },
                    y: {
                        beginAtZero: true,
                        grid: { color: gridColor, drawBorder: false, borderDash: [5, 5] },
                        ticks: {
                            color: textColor,
                            font: { family: "'Inter', sans-serif", size: 11 },
                            callback: (val) => "$" + val.toLocaleString(),
                            padding: 10
                        },
                    },
                },
            },
        });
    }
}

CustomDashboard.template = "custom_dashboard.CustomDashboard";
registry.category("actions").add("custom_dashboard", CustomDashboard);
