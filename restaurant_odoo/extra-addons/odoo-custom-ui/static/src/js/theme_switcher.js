/** @odoo-module **/

import { session } from "@web/session";

export function applyThemeVariables() {
    const config = session.odoo_custom_ui || {};
    const root = document.documentElement;

    // Load Google Fonts dynamically to avoid breaking SCSS compilation
    loadGoogleFonts();

    // Colors
    if (config.primary_color) root.style.setProperty('--custom-primary', config.primary_color);
    if (config.secondary_color) root.style.setProperty('--custom-secondary', config.secondary_color);
    if (config.accent_color) root.style.setProperty('--custom-accent', config.accent_color);
    if (config.hover_color) {
        root.style.setProperty('--custom-navbar-hover', config.hover_color);
        root.style.setProperty('--custom-button-hover', config.hover_color);
    }

    // Layout
    if (config.border_radius) root.style.setProperty('--custom-border-radius', config.border_radius);
    if (config.card_shadow) root.style.setProperty('--custom-card-shadow', config.card_shadow);
    if (config.font_family) root.style.setProperty('--custom-font-family', config.font_family);

    // Modes (handled via body classes for CSS targeting)
    // We must wait for body to be available if this script executes early in the head
    if (document.body) {
        applyBodyClasses(config);
    } else {
        document.addEventListener('DOMContentLoaded', () => applyBodyClasses(config));
    }
}

function applyBodyClasses(config) {
    if (config.background_style) {
        document.body.classList.remove('theme-light', 'theme-dark', 'theme-mixed');
        document.body.classList.add(`theme-${config.background_style}`);
    }

    if (config.sidebar_mode) {
        document.body.classList.remove('sidebar-default', 'sidebar-compact', 'sidebar-hidden');
        document.body.classList.add(`sidebar-${config.sidebar_mode}`);
    }

    if (config.button_style) {
        document.body.classList.remove('btn-style-solid', 'btn-style-outline', 'btn-style-soft');
        document.body.classList.add(`btn-style-${config.button_style}`);
    }

    if (config.header_mode) {
        document.body.classList.remove('header-default', 'header-floating', 'header-compact');
        document.body.classList.add(`header-${config.header_mode}`);
    }

    if (config.input_style) {
        document.body.classList.remove('input-style-bordered', 'input-style-underlined', 'input-style-non-bordered', 'input-style-rounded');
        document.body.classList.add(`input-style-${config.input_style}`);
    }
}

function loadGoogleFonts() {
    const fonts = [
        'Inter:wght@300;400;500;600;700',
        'Roboto:wght@300;400;500;700',
        'Open+Sans:wght@300;400;500;600;700',
        'Montserrat:wght@300;400;500;600;700',
        'Poppins:wght@300;400;500;600;700',
        'Lato:wght@300;400;700',
        'Ubuntu:wght@300;400;500;700'
    ];
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = `https://fonts.googleapis.com/css2?family=${fonts.join('&family=')}&display=swap`;
    document.head.appendChild(link);
}

// Execute immediately when the file loads for variables, body classes wait if needed.
applyThemeVariables();
