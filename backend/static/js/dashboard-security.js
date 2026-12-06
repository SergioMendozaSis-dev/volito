(function () {
    'use strict';

    const nativeFetch = window.fetch.bind(window);
    const safeMethods = new Set(['GET', 'HEAD', 'OPTIONS']);

    function readCsrfCookie() {
        const match = document.cookie.match(/(?:^|;\s*)XSRF-TOKEN=([^;]+)/);
        return match ? decodeURIComponent(match[1]) : '';
    }

    window.fetch = function (input, init = {}) {
        const inputUrl = typeof input === 'string' || input instanceof URL ? String(input) : input.url;
        const requestUrl = new URL(inputUrl, window.location.href);
        const requestMethod = input instanceof Request ? input.method : 'GET';
        const method = String(init.method || requestMethod).toUpperCase();
        const requestHeaders = input instanceof Request ? input.headers : undefined;
        const headers = new Headers(init.headers || requestHeaders);

        if (requestUrl.origin === window.location.origin && !safeMethods.has(method)) {
            const csrfToken = readCsrfCookie();
            if (csrfToken) headers.set('X-XSRF-TOKEN', csrfToken);
        }

        return nativeFetch(input, {
            ...init,
            headers,
            credentials: init.credentials || 'same-origin'
        });
    };

    const legacyHandlers = {
        click: {
            "switchTab('dashboard')": () => window.switchTab('dashboard'),
            "switchTab('simulator')": () => window.switchTab('simulator'),
            "switchTab('devices')": () => window.switchTab('devices'),
            "switchTab('vision')": () => window.switchTab('vision'),
            "switchTab('sales')": () => window.switchTab('sales'),
            "switchTab('products')": () => window.switchTab('products'),
            "switchTab('alerts')": () => window.switchTab('alerts'),
            'toggleTabs()': () => window.toggleTabs(),
            'toggleAudioMute()': () => window.toggleAudioMute(),
            "showRobotFace('IDLE', true)": () => window.showRobotFace('IDLE', true),
            "setQuickPrompt('Hola Donnie, ¿qué laptops o tarjetas gráficas tienes disponibles?')": () => window.setQuickPrompt('Hola Donnie, ¿qué laptops o tarjetas gráficas tienes disponibles?'),
            "setQuickPrompt('Quiero comprar la Laptop ASUS ROG Zephyrus G14')": () => window.setQuickPrompt('Quiero comprar la Laptop ASUS ROG Zephyrus G14'),
            'sendVoiceTurn()': () => window.sendVoiceTurn(),
            'toggleSpeechRecording()': () => window.toggleSpeechRecording(),
            'confirmRealPayment()': () => window.confirmRealPayment(),
            'saveByokConfig()': () => window.saveByokConfig(),
            'clearByokConfig()': () => window.clearByokConfig(),
            "trigger('idle')": () => window.trigger('idle'),
            "trigger('listening')": () => window.trigger('listening'),
            "trigger('thinking')": () => window.trigger('thinking'),
            "trigger('speaking')": () => window.trigger('speaking'),
            "trigger('product')": () => window.trigger('product'),
            "trigger('qr')": () => window.trigger('qr'),
            "setOrderFilter('all')": () => window.setOrderFilter('all'),
            "setOrderFilter('paid')": () => window.setOrderFilter('paid'),
            "setOrderFilter('pending')": () => window.setOrderFilter('pending'),
            "setOrderFilter('cancelled')": () => window.setOrderFilter('cancelled'),
            "openProductEditor('new')": () => window.openProductEditor('new'),
            "document.getElementById('product-editor-form').requestSubmit()": () => document.getElementById('product-editor-form')?.requestSubmit(),
            'addEditorVariantRow()': () => window.addEditorVariantRow(),
            "document.getElementById('prod-edit-file-input').click()": () => document.getElementById('prod-edit-file-input')?.click(),
            'testCurrentEditorProductOnTotem()': () => window.testCurrentEditorProductOnTotem(),
            'syncEditorProductRAG()': () => window.syncEditorProductRAG(),
            'closeOrderDetailModal()': () => window.closeOrderDetailModal(),
            'closeOrderQrModal()': () => window.closeOrderQrModal(),
            'projectActiveQrOnTotem()': () => window.projectActiveQrOnTotem()
        },
        change: {
            'toggleEditorVariantsSection(this.checked)': (element) => window.toggleEditorVariantsSection(element.checked),
            'uploadEditorImageToCloudinary(this)': (element) => window.uploadEditorImageToCloudinary(element)
        },
        input: {
            'handleEditorNameInput(this.value)': (element) => window.handleEditorNameInput(element.value),
            "document.getElementById('prod-edit-img-preview').src = this.value || '/iot/product-image/catalogo-general'": (element) => {
                const preview = document.getElementById('prod-edit-img-preview');
                if (preview) preview.src = window.safeImageUrl
                    ? window.safeImageUrl(element.value || '/iot/product-image/catalogo-general')
                    : '/iot/product-image/catalogo-general';
            }
        },
        keydown: {
            "if(event.key==='Enter') sendVoiceTurn()": (element, event) => {
                if (event.key === 'Enter') window.sendVoiceTurn();
            }
        },
        keyup: {
            'filterCatalogTable()': () => window.filterCatalogTable(),
            'filterSalesTable()': () => window.filterSalesTable()
        },
        submit: {
            'handleProductEditorSubmit(event)': (element, event) => window.handleProductEditorSubmit(event)
        }
    };

    const actionHandlers = {
        closeOrderDetailModal: () => window.closeOrderDetailModal(),
        deleteProductAction: (...args) => window.deleteProductAction(...args),
        openOrderDetailModal: (...args) => window.openOrderDetailModal(...args),
        openOrderQrModal: (...args) => window.openOrderQrModal(...args),
        openProductEditor: (...args) => window.openProductEditor(...args),
        removeEditorVariantRow: (element) => window.removeEditorVariantRow(element),
        showOrderQrOnTotem: (...args) => window.showOrderQrOnTotem(...args),
        showProductOnTotem: (...args) => window.showProductOnTotem(...args),
        switchTab: (...args) => window.switchTab(...args),
        syncProductRAGAction: (...args) => window.syncProductRAGAction(...args),
        trigger: (...args) => window.trigger(...args),
        updateOrderStatusAction: (...args) => window.updateOrderStatusAction(...args)
    };

    for (const eventName of Object.keys(legacyHandlers)) {
        document.addEventListener(eventName, (event) => {
            const attribute = `data-legacy-${eventName}`;
            const element = event.target instanceof Element ? event.target.closest(`[${attribute}]`) : null;
            if (!element) return;
            const handler = legacyHandlers[eventName][element.getAttribute(attribute)];
            if (!handler) return;
            if (eventName === 'submit') event.preventDefault();
            handler(element, event);
        });
    }

    document.addEventListener('click', (event) => {
        const element = event.target instanceof Element ? event.target.closest('[data-action]') : null;
        if (!element) return;
        const action = actionHandlers[element.dataset.action];
        if (!action) return;

        let args = [];
        try {
            args = JSON.parse(element.dataset.actionArgs || '[]');
            if (!Array.isArray(args)) return;
        } catch (_) {
            return;
        }

        if (element.dataset.action === 'removeEditorVariantRow') action(element);
        else action(...args);
    });

    document.addEventListener('error', (event) => {
        const image = event.target;
        if (!(image instanceof HTMLImageElement) || !image.dataset.imageFallback || image.dataset.fallbackApplied) return;
        image.dataset.fallbackApplied = 'true';
        image.src = image.dataset.imageFallback;
    }, true);

    const loginForm = document.querySelector('form[action="/iot/login"]');
    if (loginForm) {
        loginForm.addEventListener('submit', async (event) => {
            event.preventDefault();
            const submitButton = loginForm.querySelector('button[type="submit"]');
            const errorBox = document.getElementById('login-error');
            if (submitButton) submitButton.disabled = true;
            if (errorBox) errorBox.hidden = true;

            try {
                const formData = new FormData(loginForm);
                const response = await window.fetch(loginForm.action, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        username: formData.get('username'),
                        password: formData.get('password')
                    })
                });
                if (!response.ok) {
                    const result = await response.json().catch(() => ({}));
                    throw new Error(result.detail || 'No se pudo iniciar sesión. Verifica tus datos.');
                }
                window.location.assign('/iot/dashboard');
            } catch (error) {
                if (errorBox) {
                    const message = errorBox.querySelector('span');
                    if (message) message.textContent = error.message;
                    errorBox.hidden = false;
                }
            } finally {
                if (submitButton) submitButton.disabled = false;
            }
        });
    }

    const logoutButton = document.getElementById('dashboard-logout');
    if (logoutButton) {
        logoutButton.addEventListener('click', async () => {
            logoutButton.disabled = true;
            try {
                const response = await window.fetch('/iot/logout', { method: 'POST' });
                if (!response.ok) throw new Error('No se pudo cerrar la sesión.');
                window.location.assign('/iot/login');
            } catch (error) {
                logoutButton.disabled = false;
                window.alert(error.message);
            }
        });
    }
})();
