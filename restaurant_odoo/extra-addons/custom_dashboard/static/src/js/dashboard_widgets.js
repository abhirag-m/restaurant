/** @odoo-module **/
/**
 * Dashboard Widgets Helper
 * Loads Chart.js from CDN if not already available
 */

(function () {
    if (typeof Chart === "undefined") {
        const script = document.createElement("script");
        script.src = "https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js";
        script.async = false;
        document.head.appendChild(script);
    }
})();
