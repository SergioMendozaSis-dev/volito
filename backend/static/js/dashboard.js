let ws = null;
        let audioCtx = null;
        let nextAudioTime = 0;
        let visualOverlayLocked = false;

        function escapeHtml(value) {
            return String(value ?? '').replace(/[&<>"']/g, char => ({
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#39;'
            })[char]);
        }

        function safeJsArg(value) {
            return escapeHtml(JSON.stringify(String(value ?? '')));
        }

        function safeImageUrl(value, fallback = '/iot/product-image/catalogo-general') {
            const raw = String(value ?? '').trim();
            try {
                const parsed = new URL(raw, window.location.origin);
                if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') return fallback;
                if (parsed.origin === window.location.origin) {
                    return `${parsed.pathname}${parsed.search}`;
                }
                return parsed.href;
            } catch (_) {
                return fallback;
            }
        }

        function safeNumber(value, fallback = 0) {
            const parsed = Number(value);
            return Number.isFinite(parsed) ? parsed : fallback;
        }

        const voiceInputEl = document.getElementById('voice-text-input');
        const tokenBadgeEl = document.getElementById('token-usage-badge');
        const previewImgEl = document.getElementById('tft-preview-img');
        const paidBoxEl = document.getElementById('tft-paid-box');
        const paidAmountEl = document.getElementById('tft-paid-amount');
        const paidOrderEl = document.getElementById('tft-paid-order');
        const faceBoxEl = document.getElementById('tft-face-box');
        const faceLabelEl = document.getElementById('robot-face-label');
        const simStatePillEl = document.getElementById('sim-state-pill');
        const backFaceBtnEl = document.getElementById('btn-back-face');
        const captionEl = document.getElementById('tft-caption');
        const logEl = document.getElementById('log');
        const wsBadgeEl = document.getElementById('ws-badge');
        const byokProviderEl = document.getElementById('byok-provider');
        const byokKeyInputEl = document.getElementById('byok-key-input');
        const byokStatusEl = document.getElementById('byok-status');

        let lastMetricsData = null;

        const tabConfigs = {
            dashboard: {
                title: 'Resumen del negocio',
                subtitle: 'Conoce el rendimiento de tu negocio y el estado de tus tótems en tiempo real.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            },
            simulator: {
                title: 'Control del Bot & Tótem Físico',
                subtitle: 'Prueba en vivo la cara del robot ("El Bicho"), conversación IA, QR bancario BNB y hardware ESP32.',
                toggleBtn: '📊 Ver Métricas Ejecutivas'
            },
            devices: {
                title: 'Flota de Dispositivos IoT',
                subtitle: 'Monitoreo en vivo de tótems ESP32-S3, telemetría de hardware, Wi-Fi y periféricos.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            },
            sales: {
                title: 'Registro Transaccional de Ventas & QR',
                subtitle: 'Historial completo de órdenes generadas por el bot y confirmadas por pasarela BNB QR.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            },
            products: {
                title: 'Catálogo de Productos & Sincronización RAG',
                subtitle: 'Gestión de productos, imágenes en Cloudinary y vectores de conocimiento para la IA.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            },
            'product-edit': {
                title: 'Editor de Catálogo & Sincronización RAG',
                subtitle: 'Configuración detallada de producto, variantes e indexación en bot_rag_db.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            },
            alerts: {
                title: 'Centro de Alertas & Auditoría Operativa',
                subtitle: 'Eventos de red, transacciones en espera y diagnóstico del sistema.',
                toggleBtn: '📡 Consola del Tótem ("El Bicho")'
            }
        };

        function switchTab(tabName) {
            const allTabs = ['dashboard', 'simulator', 'devices', 'sales', 'products', 'product-edit', 'alerts'];
            const targetTab = allTabs.includes(tabName) ? tabName : 'dashboard';

            allTabs.forEach(t => {
                const viewEl = document.getElementById('view-' + t);
                const navEl = document.getElementById('nav-' + t);
                if (viewEl) viewEl.style.display = (t === targetTab) ? 'block' : 'none';
                if (navEl) {
                    if (targetTab === 'product-edit' && t === 'products') {
                        navEl.classList.add('active');
                    } else {
                        navEl.classList.toggle('active', t === targetTab);
                    }
                    const navButton = navEl.querySelector('button');
                    if (navButton) {
                        const isCurrent = t === targetTab || (targetTab === 'product-edit' && t === 'products');
                        if (isCurrent) navButton.setAttribute('aria-current', 'page');
                        else navButton.removeAttribute('aria-current');
                    }
                }
            });

            const cfg = tabConfigs[targetTab] || tabConfigs.dashboard;
            const titleEl = document.getElementById('tab-title');
            const subEl = document.getElementById('tab-subtitle');
            const toggleBtn = document.getElementById('btn-toggle-view');

            if (titleEl) titleEl.textContent = cfg.title;
            if (subEl) subEl.textContent = cfg.subtitle;
            if (toggleBtn) toggleBtn.textContent = cfg.toggleBtn;

            if (history.replaceState && targetTab !== 'product-edit') {
                const newUrl = window.location.pathname + (targetTab === 'dashboard' ? '' : '?tab=' + targetTab);
                window.history.replaceState({ path: newUrl }, '', newUrl);
            }

            if (targetTab === 'sales') {
                fetchAdminOrders();
            }

            if (lastMetricsData) {
                if (targetTab === 'products') renderCatalogTable(lastMetricsData.catalogo_completo);
                if (targetTab === 'devices') renderDevicesView(lastMetricsData.dispositivos_activos, lastMetricsData.metadata);
                if (targetTab === 'alerts') renderAlertsView(lastMetricsData.alertas_recientes);
            }
        }

        function toggleTabs() {
            const allTabs = ['dashboard', 'simulator', 'devices', 'sales', 'products', 'alerts'];
            const activeTab = allTabs.find(t => {
                const el = document.getElementById('view-' + t);
                return el && el.style.display !== 'none';
            }) || 'dashboard';
            switchTab(activeTab === 'simulator' ? 'dashboard' : 'simulator');
        }

        function setQuickPrompt(text) {
            voiceInputEl.value = text;
            voiceInputEl.focus();
        }

        function appendLog(text, isBinary = false) {
            const div = document.createElement('div');
            div.className = 'log-entry' + (isBinary ? ' binary' : '');
            const time = new Date().toLocaleTimeString();
            div.textContent = `[${time}] ${text}`;
            logEl.prepend(div);
        }

        let activeSources = [];
        let isAudioMuted = true; // Silenciado por defecto para evitar eco con parlantes de PC

        function updateMuteButtonUi() {
            const btn = document.getElementById('btn-audio-mute');
            const icon = document.getElementById('audio-mute-icon');
            const label = document.getElementById('audio-mute-label');
            if (!btn) return;
            if (isAudioMuted) {
                btn.style.borderColor = 'rgba(239, 68, 68, 0.4)';
                btn.style.color = '#f87171';
                btn.style.background = 'rgba(239, 68, 68, 0.1)';
                if (icon) icon.textContent = '🔇';
                if (label) label.textContent = 'Audio Silenciado';
            } else {
                btn.style.borderColor = 'rgba(0, 229, 117, 0.4)';
                btn.style.color = '#00e575';
                btn.style.background = 'rgba(0, 229, 117, 0.1)';
                if (icon) icon.textContent = '🔊';
                if (label) label.textContent = 'Audio Activo';
            }
        }

        function toggleAudioMute() {
            isAudioMuted = !isAudioMuted;
            if (isAudioMuted) {
                stopAllAudio();
            }
            updateMuteButtonUi();
        }

        function stopAllAudio() {
            for (const s of activeSources) {
                try { s.stop(); } catch (e) {}
            }
            activeSources = [];
            if (audioCtx) {
                nextAudioTime = audioCtx.currentTime;
            }
        }

        function playPcm16Chunk(arrayBuffer) {
            try {
                if (isAudioMuted) return;
                if (!audioCtx) {
                    audioCtx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
                }
                if (audioCtx.state === 'suspended') {
                    audioCtx.resume();
                }
                const int16 = new Int16Array(arrayBuffer);
                if (int16.length === 0) return;
                const float32 = new Float32Array(int16.length);
                for (let i = 0; i < int16.length; i++) {
                    float32[i] = int16[i] / 32768.0;
                }
                const audioBuffer = audioCtx.createBuffer(1, float32.length, 16000);
                audioBuffer.getChannelData(0).set(float32);
                const source = audioCtx.createBufferSource();
                source.buffer = audioBuffer;

                const gainNode = audioCtx.createGain();
                const now = audioCtx.currentTime;
                if (nextAudioTime < now) {
                    nextAudioTime = now + 0.01;
                    // Rampa suave de 15ms para eliminar cualquier chasquido o pop inicial
                    gainNode.gain.setValueAtTime(0.001, nextAudioTime);
                    gainNode.gain.linearRampToValueAtTime(1.0, nextAudioTime + 0.015);
                } else {
                    gainNode.gain.setValueAtTime(1.0, nextAudioTime);
                }

                source.connect(gainNode);
                gainNode.connect(audioCtx.destination);

                source.start(nextAudioTime);
                nextAudioTime += audioBuffer.duration;
                activeSources.push(source);
                source.onended = () => {
                    const idx = activeSources.indexOf(source);
                    if (idx > -1) activeSources.splice(idx, 1);
                };
            } catch (e) {}
        }

        function showRobotFace(stateName = 'IDLE', forceUnlock = false) {
            const normState = (stateName || 'IDLE').toUpperCase();
            if (simStatePillEl) simStatePillEl.textContent = normState;
            faceBoxEl.setAttribute('data-state', normState);
            faceLabelEl.textContent = `EL BICHO: ${normState}`;

            if (forceUnlock) {
                visualOverlayLocked = false;
            }

            if (!visualOverlayLocked) {
                previewImgEl.style.display = 'none';
                paidBoxEl.style.display = 'none';
                faceBoxEl.style.display = 'flex';
                backFaceBtnEl.style.display = 'none';
                const descriptions = {
                    IDLE: 'El Bicho en espera (IDLE)',
                    LISTENING: 'El Bicho escuchando micrófono...',
                    THINKING: 'El Bicho pensando respuesta IA...',
                    SPEAKING: 'El Bicho hablando (Audio PCM 16kHz)...'
                };
                captionEl.textContent = descriptions[normState] || `Estado: ${normState}`;
            }
        }

        function updateTftPreview(imageUrl, label) {
            if (!imageUrl) return;
            visualOverlayLocked = true;
            paidBoxEl.style.display = 'none';
            faceBoxEl.style.display = 'none';
            const previewUrl = new URL(imageUrl, window.location.href);
            previewUrl.searchParams.set('_preview', Date.now().toString());
            previewImgEl.src = previewUrl.toString();
            previewImgEl.style.display = 'block';
            backFaceBtnEl.style.display = 'block';
            captionEl.textContent = label || 'Imagen 240x240 cargada';
        }

        function showTftPaidScreen(orderId, amount, message) {
            visualOverlayLocked = true;
            previewImgEl.style.display = 'none';
            faceBoxEl.style.display = 'none';
            paidBoxEl.style.display = 'flex';
            backFaceBtnEl.style.display = 'block';
            paidAmountEl.textContent = amount || 'Bs. 140.00';
            paidOrderEl.textContent = (orderId || 'ORD-7158e33a').slice(0, 18);
            captionEl.textContent = message || '¡Pago recibido con éxito!';
        }

        function handleVisualEventPayload(ev, forceFaceOnState = false) {
            if (!ev || !ev.type) return;
            if (ev.type === 'SHOW_PRODUCT' && ev.image_url) {
                updateTftPreview(ev.image_url, `${ev.name} (${ev.price})`);
            } else if (ev.type === 'SHOW_QR' && ev.qr_image_url) {
                updateTftPreview(ev.qr_image_url, `QR ${ev.order_id} (${ev.amount})`);
            } else if (ev.type === 'PAYMENT_CONFIRMED') {
                showTftPaidScreen(ev.order_id, ev.amount, ev.message);
            } else if (ev.type === 'PEOPLE_COUNT_UPDATED') {
                const inEl = document.getElementById('kpi-people-in');
                const outEl = document.getElementById('kpi-people-out');
                const occEl = document.getElementById('kpi-people-occ');
                if (inEl && ev.total_in !== undefined) inEl.textContent = ev.total_in;
                if (outEl && ev.total_out !== undefined) outEl.textContent = ev.total_out;
                if (occEl && ev.current_occupancy !== undefined) occEl.textContent = ev.current_occupancy;
            } else if (ev.type === 'INTERRUPT') {
                stopAllAudio();
                showRobotFace('LISTENING', true);
            } else if (ev.type === 'STATE' && ev.state) {
                const st = ev.state.toUpperCase();
                if (st === 'SPEAKING' || st === 'LISTENING') {
                    stopAllAudio();
                }
                const shouldUnlock = forceFaceOnState || st === 'LISTENING' || st === 'THINKING' || st === 'SPEAKING' || st === 'IDLE';
                showRobotFace(st, shouldUnlock);
            } else if (ev.type === 'BOT_REPLY' && (ev.message || ev.text)) {
                appendLog(`Donnie -> "${ev.message || ev.text}"`);
                showRobotFace('SPEAKING', true);
            }
        }

        async function trigger(eventName) {
            try {
                if (['idle', 'listening', 'thinking', 'speaking'].includes(eventName)) {
                    showRobotFace(eventName.toUpperCase(), true);
                }
                const res = await fetch(`/iot/simulate/${eventName}`, {
                    method: 'POST',
                    headers: {}
                });
                const data = await res.json();
                if (data && data.payload) {
                    const isStateBtn = ['idle', 'listening', 'thinking', 'speaking'].includes(eventName);
                    handleVisualEventPayload(data.payload, isStateBtn);
                }
                appendLog(`POST /iot/simulate/${eventName} -> notificados: ${data.clients_notified}`);
            } catch (err) {
                appendLog(`Error al disparar ${eventName}: ${err}`);
            }
        }

        async function confirmRealPayment() {
            try {
                const res = await fetch('/iot/confirm-payment', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ speak: true })
                });
                const data = await res.json();
                showTftPaidScreen(data.order_id, data.amount, '¡Pago recibido con éxito!');
                appendLog(`POST /iot/confirm-payment -> orden=${data.order_id} (${data.amount}) db_updated=${data.db_updated}`);
                fetchMetrics();
            } catch (err) {
                appendLog(`Error al confirmar pago: ${err}`);
            }
        }

        let recognition = null;
        let isRecordingSpeech = false;

        function initSpeechRecognition() {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                appendLog('[VOZ] Tu navegador no soporta Web Speech API directa. Podés escribir en el campo y hacer clic en Enviar.');
                return null;
            }
            const rec = new SpeechRecognition();
            rec.lang = 'es-419';
            rec.continuous = false;
            rec.interimResults = true;

            rec.onstart = function() {
                isRecordingSpeech = true;
                const btn = document.getElementById('btn-mic');
                if (btn) {
                    btn.innerHTML = '🔴 Escuchando...';
                    btn.style.background = '#ef4444';
                    btn.style.borderColor = '#dc2626';
                }
                showRobotFace('LISTENING', true);
                appendLog('[MIC] Micrófono abierto. Hablá ahora...');
            };

            rec.onresult = function(event) {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    transcript += event.results[i][0].transcript;
                }
                if (voiceInputEl) {
                    voiceInputEl.value = transcript;
                }
            };

            rec.onerror = function(event) {
                console.error('Speech error', event);
                appendLog(`[MIC] Aviso de micrófono: ${event.error}`);
                stopSpeechRecording();
            };

            rec.onend = function() {
                stopSpeechRecording();
                const text = (voiceInputEl.value || '').trim();
                if (text) {
                    sendVoiceTurn();
                }
            };

            return rec;
        }

        function toggleSpeechRecording() {
            if (isRecordingSpeech) {
                if (recognition) recognition.stop();
                stopSpeechRecording();
            } else {
                if (!recognition) recognition = initSpeechRecognition();
                if (recognition) {
                    try {
                        recognition.start();
                    } catch (e) {
                        console.warn(e);
                    }
                } else {
                    sendVoiceTurn();
                }
            }
        }

        function stopSpeechRecording() {
            isRecordingSpeech = false;
            const btn = document.getElementById('btn-mic');
            if (btn) {
                btn.innerHTML = '🎤 Dictar por Micrófono';
                btn.style.background = '#0f172a';
                btn.style.borderColor = '#334155';
            }
        }

        async function sendVoiceTurn() {
            const text = (voiceInputEl.value || '').trim();
            if (!text) {
                appendLog('[AVISO] Escribe un mensaje o haz clic en "Empezar a Hablar".');
                return;
            }
            showRobotFace('THINKING', true);
            appendLog(`Usuario -> "${text}"`);
            try {
                const res = await fetch('/iot/voice-turn', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text, device_id: 'ESP32-TOTEM-01' })
                });
                if (!res.ok) {
                    const errBody = await res.json().catch(() => ({}));
                    appendLog(`Error HTTP ${res.status}: ${errBody.detail || res.statusText}`);
                    showRobotFace('IDLE', true);
                    return;
                }
                const data = await res.json();
                if (typeof data.tokens_used === 'number') {
                    tokenBadgeEl.textContent = `Tokens: ${data.tokens_used} tokens`;
                }
                if (data.visual_event) {
                    handleVisualEventPayload(data.visual_event, false);
                } else {
                    showRobotFace('SPEAKING', true);
                }
                appendLog(
                    `Donnie (${data.intent}) [${data.tokens_used ?? 0} tokens] -> "${data.message}" (${data.pcm_bytes_sent} bytes PCM)`
                );
            } catch (err) {
                appendLog(`Error en /iot/voice-turn: ${err}`);
                showRobotFace('IDLE', true);
            }
        }

        async function refreshByokStatus() {
            try {
                const res = await fetch('/iot/llm-config', {
                    headers: {}
                });
                const data = await res.json();
                byokProviderEl.value = data.provider || 'gemini';
                if (data.has_custom_key) {
                    byokStatusEl.textContent = `Llave: ${data.masked_key} (${data.provider.toUpperCase()})`;
                } else {
                    byokStatusEl.textContent = 'Llave del Servidor (.env)';
                }
            } catch (e) {}
        }

        async function saveByokConfig() {
            const provider = byokProviderEl.value;
            const apiKey = (byokKeyInputEl.value || '').trim();
            try {
                const res = await fetch('/iot/llm-config', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ provider, api_key: apiKey })
                });
                const data = await res.json();
                byokKeyInputEl.value = '';
                await refreshByokStatus();
                appendLog(`BYOK actualizado -> proveedor=${data.provider}, custom=${data.has_custom_key}`);
            } catch (err) {
                appendLog(`Error guardando BYOK: ${err}`);
            }
        }

        async function clearByokConfig() {
            try {
                const provider = byokProviderEl.value;
                await fetch('/iot/llm-config', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ provider, api_key: '' })
                });
                byokKeyInputEl.value = '';
                await refreshByokStatus();
                appendLog('BYOK restaurado a las llaves por defecto.');
            } catch (err) {
                appendLog(`Error limpiando BYOK: ${err}`);
            }
        }

        async function fetchMetrics() {
            try {
                const res = await fetch('/iot/dashboard/metrics', {
                    headers: {}
                });
                if (!res.ok) return;
                const data = await res.json();
                renderMetrics(data);

                const countRes = await fetch('/iot/events/people-count');
                if (countRes.ok) {
                    const cData = await countRes.json();
                    if (cData && cData.data) {
                        const inEl = document.getElementById('kpi-people-in');
                        const outEl = document.getElementById('kpi-people-out');
                        const occEl = document.getElementById('kpi-people-occ');
                        if (inEl) inEl.textContent = cData.data.total_in;
                        if (outEl) outEl.textContent = cData.data.total_out;
                        if (occEl) occEl.textContent = cData.data.current_occupancy;
                    }
                }
            } catch (err) {
                console.error('Error cargando métricas:', err);
            }
        }

        function renderMetrics(data) {
            if (!data || !data.kpis) return;
            lastMetricsData = data;
            const k = data.kpis;
            document.getElementById('kpi-ventas').textContent = k.ventas_completadas.valor;
            document.getElementById('kpi-mensajes').textContent = k.mensajes_por_venta.valor;
            document.getElementById('kpi-conversion').textContent = k.conversion_compra.valor;
            document.getElementById('kpi-totems').textContent = k.totems_operativos.valor;
            document.getElementById('revenue-total-val').textContent = k.ingresos_totales_bs;

            const badgeEl = document.getElementById('totem-status-badge');
            if (badgeEl && data.metadata) {
                const devs = data.metadata.active_devices || 0;
                badgeEl.textContent = devs > 0 ? `• ${devs} en línea` : '• Standby';
                badgeEl.className = devs > 0 ? 'status-pill normal' : 'status-pill warn';
            }

            if (data.embudo && data.embudo.length >= 4) {
                document.getElementById('funnel-c1').textContent = data.embudo[0].conteo.toLocaleString();
                document.getElementById('funnel-c2').textContent = data.embudo[1].conteo.toLocaleString();
                document.getElementById('funnel-c3').textContent = data.embudo[2].conteo.toLocaleString();
                document.getElementById('funnel-c4').textContent = data.embudo[3].conteo.toLocaleString();
            }

            // Actualizar productos top dinámicamente
            if (data.productos_top && data.productos_top.length > 0) {
                const prodCont = document.getElementById('top-products-container');
                if (prodCont) {
                    prodCont.innerHTML = data.productos_top.map(p => `
                        <div class="product-row">
                            <div class="product-rank">${safeNumber(p.rank)}</div>
                            <img class="product-thumb" src="${escapeHtml(safeImageUrl(p.image_url))}" alt="${escapeHtml(p.name)}" onerror="this.style.opacity='0.5'">
                            <div class="product-info">
                                <div class="product-name">${escapeHtml(p.name)}</div>
                                <div class="product-queries">${safeNumber(p.consultas)} consultas/ventas &bull; ${escapeHtml(p.precio)}</div>
                            </div>
                            <div class="product-share">${safeNumber(p.share_pct)}%</div>
                        </div>
                    `).join('');
                }
            }

            // Actualizar telemetría IoT dinámica
            if (data.telemetria_iot && data.telemetria_iot.length > 0) {
                const tableBody = document.getElementById('iot-table-body');
                if (tableBody) {
                    const iconMap = {
                        thermometer: '🌡️',
                        wifi: '📶',
                        screen: '🖥️',
                        mic: '🎙️',
                        chip: '⚡'
                    };
                    tableBody.innerHTML = data.telemetria_iot.map(n => `
                        <tr>
                            <td>
                                <div class="iot-node-label">
                                    <span>${iconMap[n.icono] || '⚡'}</span>
                                    <span>${escapeHtml(n.nombre)}</span>
                                </div>
                            </td>
                            <td class="iot-node-val">${escapeHtml(n.valor)}</td>
                            <td style="text-align: right;">
                                <span class="status-pill ${n.estado === 'Normal' || n.estado === 'Activo' ? 'normal' : 'warn'}">${escapeHtml(n.estado)}</span>
                            </td>
                        </tr>
                    `).join('');
                }
            }

            // Actualizar alertas
            if (data.alertas_recientes && data.alertas_recientes.length > 0) {
                const alertsCont = document.getElementById('alerts-container');
                if (alertsCont) {
                    alertsCont.innerHTML = data.alertas_recientes.map(a => {
                        const level = ['normal', 'warn', 'danger'].includes(a.nivel) ? a.nivel : 'warn';
                        return `
                        <div class="alert-card">
                            <div class="alert-icon ${level}">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                            </div>
                            <div class="alert-body">
                                <div class="alert-title">${escapeHtml(a.titulo)}</div>
                                <div class="alert-time">${escapeHtml(a.tiempo)} &bull; ${escapeHtml(a.ubicacion)}</div>
                            </div>
                            <span class="alert-arrow">&rsaquo;</span>
                        </div>
                    `;
                    }).join('');
                }
            }

            // Actualizar curva de ventas (7 días)
            if (data.rendimiento_ventas && Array.isArray(data.rendimiento_ventas.puntos) && data.rendimiento_ventas.puntos.length > 0) {
                const pts = data.rendimiento_ventas.puntos.slice(-30);
                const montos = pts.map(p => Math.max(0, Math.min(safeNumber(p.monto), 1_000_000_000)));
                const maxMonto = Math.max(...montos, 1.0);
                const w = 320, h = 120, padY = 20, effH = h - padY * 2;
                const coords = pts.map((p, i) => {
                    const x = 10 + i * (300 / Math.max(1, pts.length - 1));
                    const monto = Math.max(0, Math.min(safeNumber(p.monto), 1_000_000_000));
                    const y = h - padY - (monto / maxMonto) * effH;
                    return { x: Math.round(x), y: Math.round(y) };
                });
                const pathD = coords.reduce((acc, pt, i) => `${acc} ${i === 0 ? 'M' : 'L'} ${pt.x},${pt.y}`, '');
                const areaD = `${pathD} L ${coords[coords.length - 1].x},${h} L ${coords[0].x},${h} Z`;
                const circles = coords.map((c, i) => `<circle cx="${c.x}" cy="${c.y}" r="${i === coords.length - 1 ? 4.5 : 3}" fill="${i === coords.length - 1 ? '#ffffff' : '#00e575'}" stroke="#00e575" stroke-width="2" />`).join('');

                const svgEl = document.getElementById('sales-chart-svg');
                if (svgEl) {
                    svgEl.innerHTML = `
                        <defs>
                            <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="0%" stop-color="#00e575" stop-opacity="0.32" />
                                <stop offset="100%" stop-color="#00e575" stop-opacity="0.00" />
                            </linearGradient>
                        </defs>
                        <line x1="0" y1="20" x2="320" y2="20" stroke="#18232e" stroke-dasharray="3,3" />
                        <line x1="0" y1="60" x2="320" y2="60" stroke="#18232e" stroke-dasharray="3,3" />
                        <line x1="0" y1="100" x2="320" y2="100" stroke="#18232e" stroke-dasharray="3,3" />
                        <path d="${areaD}" fill="url(#areaGradient)" />
                        <path d="${pathD}" fill="none" stroke="#00e575" stroke-width="2.5" />
                        ${circles}
                    `;
                }

                const datesEl = document.getElementById('chart-dates-row');
                if (datesEl) {
                    datesEl.innerHTML = pts.map(p => `<span>${escapeHtml(p.fecha)}</span>`).join('');
                }
            }

            // Actualizar pestañas expandidas (Ventas, Catálogo, Dispositivos, Alertas)
            renderSalesTable(data.ordenes_recientes);
            renderCatalogTable(data.catalogo_completo);
            renderDevicesView(data.dispositivos_activos, data.metadata);
            renderAlertsView(data.alertas_recientes);
        }

        let cachedOrdersList = [];
        let currentOrderFilter = 'all';
        let activeQrModalData = { uuid: '', total: 0.0, orderId: null };

        function setOrderFilter(status) {
            currentOrderFilter = status;
            ['all', 'paid', 'pending', 'cancelled'].forEach(s => {
                const btn = document.getElementById('order-filter-' + s);
                if (btn) btn.classList.toggle('active', s === status);
            });
            applyOrderFilters();
        }

        function filterSalesTable() {
            applyOrderFilters();
        }

        function applyOrderFilters() {
            const q = (document.getElementById('sales-search-input')?.value || '').toLowerCase().trim();
            const filtered = cachedOrdersList.filter(o => {
                const matchesStatus = (currentOrderFilter === 'all') || (o.status === currentOrderFilter);
                if (!matchesStatus) return false;
                if (!q) return true;
                const searchStr = `${o.id} ${o.uuid} ${o.customer_name} ${o.customer_phone} ${o.items_summary} ${o.voucher_id} ${o.payment_method}`.toLowerCase();
                return searchStr.includes(q);
            });
            renderSalesTableRows(filtered);
        }

        async function fetchAdminOrders() {
            try {
                const res = await fetch(`/api/admin/orders`);
                if (!res.ok) return;
                const data = await res.json();
                cachedOrdersList = data.orders || [];

                if (data.kpis) {
                    const k = data.kpis;
                    const totalEl = document.getElementById('sales-kpi-total');
                    const paidEl = document.getElementById('sales-kpi-paid');
                    const pendingEl = document.getElementById('sales-kpi-pending');
                    const avgEl = document.getElementById('sales-kpi-avg');

                    if (totalEl) totalEl.textContent = `Bs. ${k.paid_revenue.toLocaleString('es-BO', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
                    if (paidEl) paidEl.textContent = k.paid_count;
                    if (pendingEl) pendingEl.textContent = k.pending_count;
                    if (avgEl) avgEl.textContent = `Bs. ${k.average_ticket.toFixed(2)}`;
                }

                applyOrderFilters();
            } catch (err) {
                console.error('Error cargando órdenes de administración:', err);
            }
        }

        function renderSalesTable(fallbackOrders) {
            if (cachedOrdersList.length === 0) {
                if (fallbackOrders && fallbackOrders.length > 0) {
                    cachedOrdersList = fallbackOrders;
                }
                fetchAdminOrders();
            } else {
                applyOrderFilters();
            }
        }

        function renderSalesTableRows(orders) {
            const tbody = document.getElementById('sales-table-body');
            if (!tbody) return;

            if (!orders || orders.length === 0) {
                tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:var(--text-sub); padding:30px;">No se encontraron órdenes con el criterio seleccionado.</td></tr>`;
                return;
            }

            tbody.innerHTML = orders.map(o => {
                let badgeClass = 'warn';
                let badgeText = '⏳ PENDIENTE';
                if (o.status === 'paid') {
                    badgeClass = 'normal';
                    badgeText = '✔ PAGADO';
                } else if (o.status === 'cancelled') {
                    badgeClass = 'danger';
                    badgeText = '❌ CANCELADO';
                }

                const uuidShort = escapeHtml((o.uuid || '').slice(0, 8));
                const safeUuid = safeJsArg(o.uuid || '');
                const orderId = Math.max(0, Math.trunc(safeNumber(o.id)));
                const safeAmount = safeNumber(o.total).toFixed(2);
                const voucherBadge = o.voucher_id
                    ? `<div style="font-family:'JetBrains Mono',monospace; font-size:0.70rem; color:var(--primary); margin-top:2px;">Voucher: ${escapeHtml(o.voucher_id)}</div>`
                    : '';

                const customerDisplay = `
                    <div style="font-weight:600; color:#ffffff;">${escapeHtml(o.customer_name || 'Cliente Tótem')}</div>
                    <div style="font-size:0.74rem; color:var(--text-sub); font-family:'JetBrains Mono',monospace;">📱 ${escapeHtml(o.customer_phone || 'Presencial')}</div>
                `;

                return `
                    <tr>
                        <td>
                            <strong style="color:#ffffff;">#${orderId}</strong>
                            <div style="font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:var(--text-sub);">${uuidShort}...</div>
                        </td>
                        <td style="font-size:0.78rem; color:var(--text-muted);">${escapeHtml(o.created_at)}</td>
                        <td>
                            ${customerDisplay}
                        </td>
                        <td>
                            <div style="font-weight:600; color:#ffffff; font-size:0.84rem;">${escapeHtml(o.items_summary)}</div>
                            <div style="font-size:0.70rem; color:var(--text-sub);">${safeNumber(o.items_count, 1)} producto(s) en orden</div>
                        </td>
                        <td>
                            <div style="font-size:0.80rem; color:var(--text-muted);">${escapeHtml(o.payment_method)}</div>
                            ${voucherBadge}
                        </td>
                        <td>
                            <span class="status-pill ${badgeClass}" style="cursor:pointer;" title="Click para ver detalle y cambiar estado" onclick="openOrderDetailModal(${orderId})">
                                ${badgeText}
                            </span>
                        </td>
                        <td style="text-align: right; font-weight:700; color:var(--primary); font-size:0.92rem;">
                            Bs. ${safeAmount}
                        </td>
                        <td style="text-align: center; white-space: nowrap;">
                            <div style="display: inline-flex; gap: 6px; align-items: center; justify-content: center;">
                                <button class="btn-table-sm btn-edit" title="Ver Detalle de Orden y Cliente" onclick="openOrderDetailModal(${orderId})">
                                    👁️ Detalle
                                </button>
                                <button class="btn-table-action" style="padding: 5px 8px; font-size: 0.76rem;" title="Ver QR BNB" onclick="openOrderQrModal(${safeUuid}, ${safeAmount}, ${orderId})">
                                    💳 QR
                                </button>
                                <button class="btn-table-action" style="padding: 5px 8px; font-size: 0.76rem;" title="Proyectar QR en pantalla ST7789" onclick="showOrderQrOnTotem(${safeUuid}, 'Bs. ${safeAmount}')">
                                    🖥️
                                </button>
                            </div>
                        </td>
                    </tr>
                `;
            }).join('');
        }

        async function openOrderDetailModal(orderId) {
            const modal = document.getElementById('order-detail-modal');
            const bodyEl = document.getElementById('detail-modal-body');
            const footerEl = document.getElementById('detail-modal-footer');
            const titleEl = document.getElementById('detail-modal-title');

            orderId = Math.max(0, Math.trunc(safeNumber(orderId)));
            if (!modal || !bodyEl) return;
            if (titleEl) titleEl.textContent = `Detalle de Orden #${orderId}`;
            bodyEl.innerHTML = `<div style="text-align:center; padding:30px; color:var(--text-sub);">⏳ Cargando detalles de la orden #${orderId}...</div>`;
            if (footerEl) footerEl.innerHTML = `<button type="button" class="btn btn-secondary" onclick="closeOrderDetailModal()">Cerrar</button>`;
            modal.classList.add('active');

            try {
                const res = await fetch(`/api/admin/orders/${orderId}`);
                if (!res.ok) throw new Error(`HTTP ${res.status}`);
                const data = await res.json();
                const o = data.order;
                const orderUuidArg = safeJsArg(o.uuid || '');
                const orderTotal = safeNumber(o.total);
                const orderTotalText = orderTotal.toFixed(2);

                let badgeHtml = '<span class="status-pill warn">⏳ PENDIENTE</span>';
                if (o.status === 'paid') badgeHtml = '<span class="status-pill normal">✔ PAGADA</span>';
                else if (o.status === 'cancelled') badgeHtml = '<span class="status-pill danger">❌ CANCELADA</span>';

                let bnbHtml = '';
                if (o.bnb_payment) {
                    const b = o.bnb_payment;
                    const paidDateStr = b.paid_at ? `&bull; Pagado el: <strong>${escapeHtml(b.paid_at)}</strong>` : '';
                    const voucherStr = b.voucher_id ? `<span style="font-family:'JetBrains Mono',monospace; color:var(--primary); font-weight:700;">${escapeHtml(b.voucher_id)}</span>` : 'Sin voucher emitido';
                    bnbHtml = `
                        <div style="background:rgba(0,229,117,0.06); border:1px solid rgba(0,229,117,0.2); border-radius:10px; padding:14px; margin-top:14px;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                                <strong style="color:var(--primary); font-size:0.86rem;">💳 Comprobante Transaccional BNB QR</strong>
                                <span class="status-pill ${b.status === 'completed' || b.status === 'PAID' ? 'normal' : 'warn'}">${escapeHtml(String(b.status || 'pending').toUpperCase())}</span>
                            </div>
                            <div style="font-size:0.80rem; color:var(--text-muted); display:flex; flex-direction:column; gap:4px;">
                                <div>Voucher Bancario: ${voucherStr}</div>
                                <div>Glosa Legal: <em>${escapeHtml(b.gloss || 'Sin glosa')}</em></div>
                                <div>Monto BNB: <strong>Bs. ${safeNumber(b.amount).toFixed(2)}</strong> ${paidDateStr}</div>
                            </div>
                        </div>
                    `;
                }

                const itemsRows = (o.items || []).map(it => `
                    <tr>
                        <td style="width:40px;">
                            <img src="${escapeHtml(safeImageUrl(it.image_url, '/iot/product-image/catalogo-general'))}"
                                 alt="${escapeHtml(it.name)}"
                                 style="width:36px; height:36px; border-radius:6px; object-fit:cover; border:1px solid var(--border);" />
                        </td>
                        <td>
                            <strong style="color:#ffffff; font-size:0.84rem;">${escapeHtml(it.name)}</strong>
                            <div style="font-size:0.72rem; color:var(--text-sub);">${escapeHtml(it.category)} &bull; slug: ${escapeHtml(it.slug)}</div>
                        </td>
                        <td style="text-align:center; font-weight:600;">${safeNumber(it.quantity)}</td>
                        <td style="text-align:right; font-size:0.82rem; color:var(--text-muted);">Bs. ${safeNumber(it.unit_price).toFixed(2)}</td>
                        <td style="text-align:right; font-weight:700; color:var(--primary); font-size:0.88rem;">Bs. ${safeNumber(it.subtotal).toFixed(2)}</td>
                    </tr>
                `).join('');

                const cleanPhone = String(o.customer.phone || '').replace(/[^0-9]/g, '');
                const waLink = cleanPhone.length >= 8
                    ? `<a href="https://wa.me/${cleanPhone}" target="_blank" style="color:var(--primary); text-decoration:none; margin-left:8px; font-size:0.75rem;">📲 Abrir WhatsApp</a>`
                    : '';

                bodyEl.innerHTML = `
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; background:#06090d; border:1px solid var(--border); border-radius:10px; padding:14px;">
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Identificador</div>
                            <div style="font-size:0.95rem; font-weight:700; color:#ffffff;">Orden #${Math.max(0, Math.trunc(safeNumber(o.id)))} ${badgeHtml}</div>
                            <div style="font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:var(--text-sub);">${escapeHtml(o.uuid)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Fecha y Creación</div>
                            <div style="font-size:0.88rem; color:#ffffff; font-weight:600;">${escapeHtml(o.created_at)}</div>
                            <div style="font-size:0.74rem; color:var(--text-muted);">Método: ${escapeHtml(o.payment_method)}</div>
                        </div>
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Cliente / Canal</div>
                            <div style="font-size:0.88rem; color:#ffffff; font-weight:600;">${escapeHtml(o.customer.name)}</div>
                            <div style="font-size:0.78rem; color:var(--text-muted); font-family:'JetBrains Mono',monospace;">
                                📱 ${escapeHtml(o.customer.phone)} ${waLink}
                            </div>
                        </div>
                        <div>
                            <div style="font-size:0.72rem; color:var(--text-sub); text-transform:uppercase;">Atención IA</div>
                            <div style="font-size:0.88rem; color:#ffffff; font-weight:600;">
                                ${o.customer.is_ai_enabled ? '🤖 Modo Autónomo Activo' : '👨‍💼 Agente Manual'}
                            </div>
                            <div style="font-size:0.74rem; color:var(--text-sub);">
                                ${safeNumber(o.customer.interaction_count)} mensajes en historial
                            </div>
                        </div>
                    </div>

                    <div style="margin-top:14px;">
                        <div style="font-size:0.84rem; font-weight:700; color:#ffffff; margin-bottom:8px;">Desglose de Productos</div>
                        <table class="darko-table" style="font-size:0.82rem;">
                            <thead>
                                <tr>
                                    <th></th>
                                    <th>Producto</th>
                                    <th style="text-align:center;">Cant.</th>
                                    <th style="text-align:right;">Precio</th>
                                    <th style="text-align:right;">Subtotal</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${itemsRows}
                            </tbody>
                        </table>
                    </div>

                    <div style="display:flex; justify-content:space-between; align-items:center; background:#06090d; border:1px solid var(--border); border-radius:10px; padding:12px 18px; margin-top:10px;">
                        <span style="font-size:0.90rem; font-weight:600; color:var(--text-muted);">Total a Liquidar:</span>
                        <span style="font-size:1.4rem; font-weight:800; color:var(--primary);">Bs. ${orderTotalText}</span>
                    </div>

                    ${bnbHtml}
                `;

                let statusButtons = '';
                if (o.status !== 'paid') {
                    statusButtons += `
                        <button type="button" class="btn btn-primary" onclick="updateOrderStatusAction(${Math.max(0, Math.trunc(safeNumber(o.id)))}, 'paid')">
                            ✔ Marcar como Pagada
                        </button>
                    `;
                } else {
                    statusButtons += `
                        <button type="button" class="btn btn-secondary" onclick="updateOrderStatusAction(${Math.max(0, Math.trunc(safeNumber(o.id)))}, 'pending')">
                            ⏳ Marcar como Pendiente
                        </button>
                    `;
                }
                if (o.status !== 'cancelled') {
                    statusButtons += `
                        <button type="button" class="btn btn-secondary" style="color:var(--badge-danger-text);" onclick="updateOrderStatusAction(${Math.max(0, Math.trunc(safeNumber(o.id)))}, 'cancelled')">
                            ❌ Cancelar Orden
                        </button>
                    `;
                }

                footerEl.innerHTML = `
                    <button type="button" class="btn btn-secondary" onclick="closeOrderDetailModal()">Cerrar</button>
                    <button type="button" class="btn btn-secondary" onclick="openOrderQrModal(${orderUuidArg}, ${orderTotal}, ${Math.max(0, Math.trunc(safeNumber(o.id)))})">
                        💳 Ver QR BNB
                    </button>
                    <button type="button" class="btn btn-secondary" onclick="showOrderQrOnTotem(${orderUuidArg}, 'Bs. ${orderTotalText}')">
                        🖥️ Proyectar en Tótem
                    </button>
                    ${statusButtons}
                `;

            } catch (err) {
                bodyEl.innerHTML = `<div style="text-align:center; padding:30px; color:var(--badge-danger-text);">❌ Error al cargar orden: ${escapeHtml(err.message)}</div>`;
            }
        }

        function closeOrderDetailModal() {
            const modal = document.getElementById('order-detail-modal');
            if (modal) modal.classList.remove('active');
        }

        async function updateOrderStatusAction(orderId, newStatus) {
            try {
                const res = await fetch(`/api/admin/orders/${orderId}/status`, {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ status: newStatus })
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

                showToast(data.message || `Orden #${orderId} actualizada`, 'success');
                openOrderDetailModal(orderId);
                fetchAdminOrders();
                fetchMetrics();
            } catch (err) {
                showToast(`Error al cambiar estado: ${err.message}`, 'error');
            }
        }

        function openOrderQrModal(uuid, amount, orderId) {
            activeQrModalData = { uuid: uuid, total: amount, orderId: orderId };
            const modal = document.getElementById('order-qr-modal');
            const imgEl = document.getElementById('qr-modal-img');
            const amountEl = document.getElementById('qr-modal-amount');
            const refEl = document.getElementById('qr-modal-ref');
            const titleEl = document.getElementById('qr-modal-title');

            if (!modal) return;
            const amtNum = parseFloat(amount) || 0.0;
            if (titleEl) titleEl.textContent = `Código QR BNB — Orden #${orderId || ''}`;
            if (amountEl) amountEl.textContent = `Bs. ${amtNum.toFixed(2)}`;
            if (refEl) refEl.textContent = `UUID: ${uuid}`;
            if (imgEl) imgEl.src = `/iot/qr-image/${encodeURIComponent(String(uuid || ''))}?amount=${amtNum.toFixed(2)}`;

            modal.classList.add('active');
        }

        function closeOrderQrModal() {
            const modal = document.getElementById('order-qr-modal');
            if (modal) modal.classList.remove('active');
        }

        function projectActiveQrOnTotem() {
            if (!activeQrModalData || !activeQrModalData.uuid) return;
            const safeAmount = `Bs. ${Number(activeQrModalData.total).toFixed(2)}`;
            showOrderQrOnTotem(activeQrModalData.uuid, safeAmount);
            showToast('QR proyectado en pantalla ST7789 del tótem', 'success');
            closeOrderQrModal();
        }

        function renderCatalogTable(catalog) {
            if (!catalog) return;
            const tbody = document.getElementById('catalog-table-body');
            const totalEl = document.getElementById('prod-kpi-total');
            const ragEl = document.getElementById('prod-kpi-rag');
            const imagesEl = document.getElementById('prod-kpi-images');

            let syncedCount = 0;
            let imagesCount = 0;

            catalog.forEach(p => {
                if (p.is_rag_synced) syncedCount++;
                if (p.image_url) imagesCount++;
            });

            if (totalEl) totalEl.textContent = catalog.length;
            if (ragEl) ragEl.textContent = `${syncedCount}/${catalog.length}`;
            if (imagesEl) imagesEl.textContent = imagesCount;

            if (tbody) {
                if (catalog.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--text-sub); padding:30px;">No se encontraron productos en ecommerce_db.</td></tr>`;
                    return;
                }
                tbody.innerHTML = catalog.map(p => {
                    const ragBadge = p.is_rag_synced
                        ? `<span class="badge-rag-synced">✔ Vectorizado en RAG</span>`
                        : `<span class="badge-rag-pending">⏳ Pendiente de Sync</span>`;

                    const safeSlug = String(p.slug || '').replace(/[^A-Za-z0-9_.-]/g, '');
                    const fallbackImg = `/iot/product-image/${encodeURIComponent(safeSlug)}`;
                    const displayImg = escapeHtml(safeImageUrl(p.image_url, fallbackImg));
                    const safeName = safeJsArg(p.name || '');
                    const safeSlugArg = safeJsArg(safeSlug);
                    const productId = Math.max(0, Math.trunc(safeNumber(p.id)));
                    const price = safeNumber(p.precio).toFixed(2);

                    return `
                        <tr>
                            <td>
                                <img class="tbl-thumb" src="${displayImg}" alt="${escapeHtml(p.name)}" onerror="this.src='${escapeHtml(fallbackImg)}'" />
                            </td>
                            <td>
                                <strong style="color:#ffffff;">${escapeHtml(p.name)}</strong>
                                <div style="font-size:0.72rem; color:var(--text-sub); font-family:'JetBrains Mono',monospace;">slug: ${escapeHtml(safeSlug)} &bull; ${escapeHtml(p.marca)}</div>
                            </td>
                            <td style="font-size:0.80rem; color:var(--text-muted);">${escapeHtml(p.categoria)}</td>
                            <td style="font-weight:700; color:var(--primary); font-size:0.90rem;">Bs. ${price}</td>
                            <td>
                                <div style="font-size:0.80rem; color:#ffffff;">${safeNumber(p.variants_count)} variante(s)</div>
                                <div style="font-size:0.72rem; color:var(--text-sub);">${safeNumber(p.total_stock)} unidades en stock</div>
                            </td>
                            <td>
                                ${ragBadge}
                            </td>
                            <td style="text-align: center; white-space: nowrap;">
                                <div style="display: inline-flex; gap: 6px; align-items: center; justify-content: center;">
                                    <button class="btn-table-sm btn-edit" title="Editar Producto y Variantes" onclick="openProductEditor(${productId})">
                                        ✏️ Editar
                                    </button>
                                    <button class="btn-table-sm btn-sync" title="Forzar Sincronización RAG" onclick="syncProductRAGAction(${productId}, ${safeName})">
                                        🔄 RAG
                                    </button>
                                    <button class="btn-table-sm btn-delete" title="Eliminar Producto" onclick="deleteProductAction(${productId}, ${safeName})">
                                        🗑️
                                    </button>
                                    <button class="btn-table-action" style="padding: 5px 8px; font-size: 0.76rem;" title="Proyectar en pantalla ST7789" onclick="showProductOnTotem(${safeSlugArg}, ${safeName}, '${price}')">
                                        🖥️
                                    </button>
                                </div>
                            </td>
                        </tr>
                    `;
                }).join('');
            }
        }

        function renderDevicesView(devices, metadata) {
            if (!devices) return;
            const container = document.getElementById('devices-cards-container');
            const activeKpiEl = document.getElementById('dev-kpi-active');
            const activeStatusEl = document.getElementById('dev-kpi-active-status');
            const monitorsKpiEl = document.getElementById('dev-kpi-monitors');

            const activeCount = metadata ? (metadata.active_devices || 0) : 0;
            const monitorsCount = metadata ? (metadata.active_monitors || 0) : 1;

            if (activeKpiEl) activeKpiEl.textContent = activeCount;
            if (activeStatusEl) {
                activeStatusEl.textContent = activeCount > 0 ? `• ${activeCount} en línea` : '• Standby';
                activeStatusEl.style.color = activeCount > 0 ? 'var(--primary)' : 'var(--badge-warn-text)';
            }
            if (monitorsKpiEl) monitorsKpiEl.textContent = monitorsCount;

            if (container) {
                container.innerHTML = devices.map(d => {
                    const isOnline = d.status === 'Online' || d.status === 'Activo';
                    const pillClass = isOnline ? 'normal' : 'warn';
                    const temperature = safeNumber(d.temperature, NaN);
                    const freeHeap = safeNumber(d.free_heap, NaN);
                    const rssi = safeNumber(d.wifi_rssi, NaN);
                    const tempStr = Number.isFinite(temperature) ? `${temperature.toFixed(1)} °C` : 'N/A';
                    const heapStr = Number.isFinite(freeHeap) ? `${Math.round(freeHeap / 1024)} KB libres` : 'N/A';
                    const rssiStr = Number.isFinite(rssi) ? (rssi === 0 ? 'Local (Cable/Loop)' : `${rssi} dBm`) : 'Sin señal';
                    const deviceType = String(d.tipo || 'Dispositivo');

                    return `
                        <div class="device-card">
                            <div class="device-card-header">
                                <div>
                                    <div class="device-title">
                                        <span>${deviceType.includes('ESP32') ? '📡' : '💻'}</span>
                                        <span>${escapeHtml(d.device_id)}</span>
                                    </div>
                                    <div class="device-sub">${escapeHtml(deviceType)} &bull; id: ${escapeHtml(d.client_id)}</div>
                                </div>
                                <span class="status-pill ${pillClass}">${escapeHtml(d.status)}</span>
                            </div>

                            <div class="device-specs-grid">
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Wi-Fi / Señal</span>
                                    <span class="device-spec-val">📶 ${rssiStr}</span>
                                </div>
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Temperatura SoC</span>
                                    <span class="device-spec-val">🌡️ ${tempStr}</span>
                                </div>
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Memoria RAM Heap</span>
                                    <span class="device-spec-val">⚡ ${heapStr}</span>
                                </div>
                                <div class="device-spec-item">
                                    <span class="device-spec-label">Display ST7789</span>
                                    <span class="device-spec-val">🖥️ ${escapeHtml(d.pantalla)}</span>
                                </div>
                            </div>

                            <div class="device-actions">
                                <button class="btn-table-action" onclick="trigger('product')" style="flex:1; justify-content:center;">
                                    🖼️ Test Pantalla
                                </button>
                                <button class="btn-table-action" onclick="trigger('speaking')" style="flex:1; justify-content:center;">
                                    🎙️ Test Audio
                                </button>
                                <button class="btn-secondary" onclick="switchTab('simulator')" style="padding:6px 12px; font-size:0.76rem;">
                                    Simulador &rarr;
                                </button>
                            </div>
                        </div>
                    `;
                }).join('');
            }
        }

        function renderAlertsView(alerts) {
            if (!alerts) return;
            const fullList = document.getElementById('full-alerts-list');
            const countPill = document.getElementById('alerts-count-pill');
            const sidebarBadge = document.getElementById('sidebar-alerts-badge');

            if (countPill) countPill.textContent = `${alerts.length} Eventos`;
            if (sidebarBadge) sidebarBadge.textContent = alerts.length;

            if (fullList) {
                fullList.innerHTML = alerts.map(a => {
                    const level = ['normal', 'warn', 'danger'].includes(a.nivel) ? a.nivel : 'warn';
                    const levelText = escapeHtml(String(a.nivel || 'warn').toUpperCase());
                    return `
                    <div class="alert-card" style="margin-bottom:12px;">
                        <div class="alert-icon ${level}">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
                        </div>
                        <div class="alert-body">
                            <div class="alert-title">${escapeHtml(a.titulo)}</div>
                            <div class="alert-time">${escapeHtml(a.tiempo)} &bull; Módulo: ${escapeHtml(a.ubicacion)} &bull; Estado: ${levelText}</div>
                        </div>
                        <span class="status-pill ${level === 'normal' ? 'normal' : level === 'danger' ? 'danger' : 'warn'}">${levelText}</span>
                    </div>
                `;
                }).join('');
            }
        }

        function filterSalesTable() {
            const q = (document.getElementById('sales-search-input')?.value || '').toLowerCase().trim();
            const rows = document.querySelectorAll('#sales-table-body tr');
            rows.forEach(r => {
                const text = r.textContent.toLowerCase();
                r.style.display = text.includes(q) ? '' : 'none';
            });
        }

        function filterCatalogTable() {
            const q = (document.getElementById('catalog-search-input')?.value || '').toLowerCase().trim();
            const rows = document.querySelectorAll('#catalog-table-body tr');
            rows.forEach(r => {
                const text = r.textContent.toLowerCase();
                r.style.display = text.includes(q) ? '' : 'none';
            });
        }

        async function showProductOnTotem(slug, name, price) {
            try {
                appendLog(`Proyectando producto '${slug}' en pantalla del Tótem ST7789...`);
                const res = await fetch(`/iot/simulate/product?slug=${encodeURIComponent(slug)}`, {
                    method: 'POST',
                    headers: {}
                });
                const data = await res.json();
                if (data && data.payload) {
                    handleVisualEventPayload(data.payload, false);
                }
                appendLog(`Producto '${name || slug}' proyectado (${data.clients_notified} nodos notificados)`);
                switchTab('simulator');
            } catch (err) {
                appendLog(`Error proyectando producto '${slug}': ${err}`);
            }
        }

        function showOrderQrOnTotem(orderUuid, amount) {
            try {
                const qrUrl = `/iot/qr-image/${encodeURIComponent(String(orderUuid || ''))}?amount=${encodeURIComponent(amount)}`;
                handleVisualEventPayload({
                    type: 'SHOW_QR',
                    qr_image_url: qrUrl,
                    order_id: orderUuid,
                    amount: amount
                }, false);
                appendLog(`QR Bancario BNB de la orden ${orderUuid} (${amount}) proyectado en ST7789`);
                switchTab('simulator');
            } catch (err) {
                appendLog(`Error proyectando QR de orden: ${err}`);
            }
        }

        function connectWs() {
            try {
                const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
                ws = new WebSocket(`${proto}//${location.host}/ws/iot?role=monitor`);
                ws.binaryType = 'arraybuffer';

                ws.onopen = () => {
                    wsBadgeEl.textContent = 'Monitor Conectado';
                    wsBadgeEl.className = 'status-pill normal';
                    appendLog('WebSocket conectado al gateway DarkoSync');
                    refreshByokStatus();
                    fetchMetrics();
                };

                ws.onmessage = (ev) => {
                    if (typeof ev.data === 'string') {
                        appendLog(`WS JSON <- ${ev.data}`);
                        try {
                            const parsed = JSON.parse(ev.data);
                            handleVisualEventPayload(parsed, false);
                        } catch (e) {}
                    } else {
                        appendLog(`WS PCM  <- Trama binaria de voz (${ev.data.byteLength} bytes)`, true);
                        playPcm16Chunk(ev.data);
                    }
                };

                ws.onclose = () => {
                    wsBadgeEl.textContent = 'Desconectado';
                    wsBadgeEl.className = 'status-pill warn';
                    setTimeout(connectWs, 3000);
                };
            } catch (e) {}
        }

        // =====================================================================
        // GESTIÓN DE PRODUCTOS, VARIANTES & CLOUDINARY (PHASE 1)
        // =====================================================================
        function showToast(msg, type = 'info') {
            const toast = document.getElementById('toast-notification');
            const toastMsg = document.getElementById('toast-msg');
            const toastIcon = document.getElementById('toast-icon');
            if (!toast) return;
            if (toastMsg) toastMsg.textContent = msg;
            if (toastIcon) {
                if (type === 'success') toastIcon.textContent = '✅';
                else if (type === 'error') toastIcon.textContent = '❌';
                else toastIcon.textContent = 'ℹ️';
            }
            toast.className = 'toast-box show' + (type === 'error' ? ' error' : '');
            setTimeout(() => {
                toast.className = 'toast-box';
            }, 3500);
        }

        function handleNameInput(val) {
            const slugInput = document.getElementById('prod-form-slug');
            if (slugInput && !slugInput.dataset.manual) {
                slugInput.value = val.toLowerCase()
                    .normalize("NFD").replace(/[̀-ͯ]/g, "")
                    .replace(/[^a-z0-9]+/g, "-")
                    .replace(/^-+|-+$/g, "");
            }
        }

        function toggleVariantsSection(checked) {
            const wrap = document.getElementById('variants-section-wrap');
            const btn = document.getElementById('btn-add-variant');
            if (wrap) wrap.style.display = checked ? 'flex' : 'none';
            if (btn) btn.style.display = checked ? 'inline-block' : 'none';
            const list = document.getElementById('variants-list');
            if (checked && list && list.children.length === 0) {
                addVariantRow();
            }
        }

        function formatAttrsForDisplay(attrs) {
            if (!attrs || typeof attrs !== 'object') return '';
            const entries = Object.entries(attrs);
            if (entries.length === 0) return '';
            return entries.map(([k, v]) => `${k}: ${v}`).join(', ');
        }

        function parseDisplayAttrs(str) {
            if (!str || !str.trim()) return {};
            const result = {};
            const parts = str.split(',');
            parts.forEach(part => {
                const idx = part.indexOf(':');
                if (idx > -1) {
                    const key = part.slice(0, idx).trim().toLowerCase();
                    const val = part.slice(idx + 1).trim();
                    if (key) result[key] = val;
                } else if (part.trim()) {
                    result['modelo'] = part.trim();
                }
            });
            return result;
        }

        function handleEditorNameInput(val) {
            const slugInput = document.getElementById('prod-edit-slug');
            if (slugInput && !slugInput.dataset.manual) {
                slugInput.value = val.toLowerCase()
                    .normalize("NFD").replace(/[̀-ͯ]/g, "")
                    .replace(/[^a-z0-9]+/g, "-")
                    .replace(/(^-|-$)+/g, "");
            }
        }

        function toggleEditorVariantsSection(checked) {
            const wrap = document.getElementById('variants-edit-section-wrap');
            const btnAdd = document.getElementById('btn-add-variant-edit');
            const list = document.getElementById('variants-edit-list');
            if (wrap) wrap.style.display = checked ? 'block' : 'none';
            if (btnAdd) btnAdd.style.display = checked ? 'inline-flex' : 'none';
            if (checked && list && list.children.length === 0) {
                addEditorVariantRow();
            }
            updateEditorVariantsBadge();
        }

        function updateEditorVariantsBadge() {
            const list = document.getElementById('variants-edit-list');
            const badge = document.getElementById('variants-count-badge');
            if (list && badge) {
                const count = list.children.length;
                badge.textContent = `${count} variante${count === 1 ? '' : 's'}`;
            }
        }

        function addEditorVariantRow(v = null) {
            const list = document.getElementById('variants-edit-list');
            if (!list) return;
            const vid = (v && v.id) ? v.id : '';
            const sku = (v && v.sku) ? v.sku : '';
            const stock = safeNumber(v && v.stock !== undefined ? v.stock : 10);
            const price = v && v.price !== null && v.price !== undefined ? safeNumber(v.price) : '';
            const attrsStr = v ? escapeHtml(formatAttrsForDisplay(v.variant_attributes)) : '';

            const row = document.createElement('div');
            row.className = 'variant-item';
            row.dataset.variantId = vid;
            row.innerHTML = `
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">SKU / Código</label>
                    <input type="text" class="form-input var-sku" placeholder="Ej: SKU-01" value="${escapeHtml(sku)}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">Stock Disp.</label>
                    <input type="number" class="form-input var-stock" placeholder="10" value="${stock}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">Precio Var. (Bs.)</label>
                    <input type="number" step="0.01" class="form-input var-price" placeholder="Base" value="${price}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; flex-direction:column; gap:4px;">
                    <label style="font-size:0.70rem; color:var(--text-sub);">Atributos (Color, Talla, Modelo)</label>
                    <input type="text" class="form-input var-attrs" placeholder="Color: Negro, Talla: M" value="${attrsStr}" style="font-size:0.80rem; padding:6px 10px;" />
                </div>
                <div style="display:flex; align-items:flex-end;">
                    <button type="button" class="btn-table-sm btn-delete" onclick="removeEditorVariantRow(this)" style="padding:7px 10px;" title="Eliminar Variante">🗑️</button>
                </div>
            `;
            list.appendChild(row);
            updateEditorVariantsBadge();
        }

        function removeEditorVariantRow(btn) {
            const item = btn.closest('.variant-item');
            if (item) {
                item.remove();
                updateEditorVariantsBadge();
            }
        }

        async function openProductEditor(productId = null) {
            const form = document.getElementById('product-editor-form');
            if (form) form.reset();

            const breadcrumbLabel = document.getElementById('editor-breadcrumb-label');
            const statusPill = document.getElementById('editor-status-pill');
            const prodIdInput = document.getElementById('prod-edit-id');
            const slugInput = document.getElementById('prod-edit-slug');
            const previewImg = document.getElementById('prod-edit-img-preview');
            const variantsList = document.getElementById('variants-edit-list');
            const hasVariantsCheckbox = document.getElementById('prod-edit-has-variants');
            const uploadStatus = document.getElementById('prod-edit-upload-status');
            const ragBadge = document.getElementById('prod-edit-rag-badge');

            if (slugInput) delete slugInput.dataset.manual;
            if (variantsList) variantsList.innerHTML = '';
            if (uploadStatus) uploadStatus.textContent = 'Preset unsigned: gymcontrol_unsigned';
            if (previewImg) previewImg.src = `/iot/product-image/catalogo-general`;

            if (slugInput) {
                slugInput.oninput = () => { slugInput.dataset.manual = 'true'; };
            }

            if (productId && productId !== 'new') {
                if (breadcrumbLabel) breadcrumbLabel.textContent = `Editar Producto #${productId}`;
                if (statusPill) {
                    statusPill.textContent = `ID #${productId}`;
                    statusPill.className = 'badge-rag-synced';
                }
                if (prodIdInput) prodIdInput.value = productId;

                try {
                    const res = await fetch(`/api/admin/products/${productId}`);
                    if (!res.ok) throw new Error(`HTTP ${res.status}`);
                    const data = await res.json();
                    const prod = data.product;

                    if (breadcrumbLabel) breadcrumbLabel.textContent = `Editar: ${prod.nombre}`;
                    document.getElementById('prod-edit-nombre').value = prod.nombre || '';
                    document.getElementById('prod-edit-slug').value = prod.slug || '';
                    if (slugInput) slugInput.dataset.manual = 'true';
                    document.getElementById('prod-edit-precio').value = prod.precio !== undefined ? prod.precio : '';
                    document.getElementById('prod-edit-categoria').value = prod.categoria || 'General';
                    document.getElementById('prod-edit-marca').value = prod.marca || '';
                    document.getElementById('prod-edit-descripcion').value = prod.descripcion || '';
                    document.getElementById('prod-edit-image-url').value = prod.image_url || '';

                    if (prod.image_url && previewImg) {
                        previewImg.src = safeImageUrl(prod.image_url);
                    } else if (previewImg && prod.slug) {
                        previewImg.src = `/iot/product-image/${prod.slug}`;
                    }

                    if (ragBadge) {
                        if (prod.is_rag_synced) {
                            ragBadge.className = 'badge-rag-synced';
                            ragBadge.textContent = '✔ Vectorizado en bot_rag_db';
                        } else {
                            ragBadge.className = 'badge-rag-pending';
                            ragBadge.textContent = '⏳ Pendiente de Sync';
                        }
                    }

                    if (prod.has_variants && hasVariantsCheckbox) {
                        hasVariantsCheckbox.checked = true;
                        toggleEditorVariantsSection(true);
                        if (prod.variants && prod.variants.length > 0) {
                            prod.variants.forEach(v => addEditorVariantRow(v));
                        } else {
                            addEditorVariantRow();
                        }
                    } else if (hasVariantsCheckbox) {
                        hasVariantsCheckbox.checked = false;
                        toggleEditorVariantsSection(false);
                    }
                } catch (err) {
                    showToast(`Error cargando producto #${productId}: ${err.message}`, 'error');
                }

                if (history.replaceState) {
                    const newUrl = window.location.pathname + `?tab=product-edit&id=${productId}`;
                    window.history.replaceState({ path: newUrl }, '', newUrl);
                }
            } else {
                if (breadcrumbLabel) breadcrumbLabel.textContent = 'Nuevo Producto';
                if (statusPill) {
                    statusPill.textContent = 'Nuevo Producto';
                    statusPill.className = 'badge-rag-pending';
                }
                if (prodIdInput) prodIdInput.value = '';
                if (hasVariantsCheckbox) {
                    hasVariantsCheckbox.checked = false;
                    toggleEditorVariantsSection(false);
                }
                if (ragBadge) {
                    ragBadge.className = 'badge-rag-pending';
                    ragBadge.textContent = '⏳ No indexado (Guardar para vectorizar)';
                }
                if (history.replaceState) {
                    const newUrl = window.location.pathname + '?tab=product-edit&id=new';
                    window.history.replaceState({ path: newUrl }, '', newUrl);
                }
            }

            switchTab('product-edit');
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        function openProductModal(productId = null) {
            openProductEditor(productId);
        }

        function closeProductModal() {
            switchTab('products');
        }

        async function uploadEditorImageToCloudinary(fileInput) {
            const file = fileInput.files && fileInput.files[0];
            if (!file) return;

            const statusEl = document.getElementById('prod-edit-upload-status');
            const previewEl = document.getElementById('prod-edit-img-preview');
            const urlInput = document.getElementById('prod-edit-image-url');

            try {
                if (statusEl) statusEl.textContent = '⏳ Subiendo a Cloudinary...';

                let cloudName = 'dikmdnsxy';
                let uploadPreset = 'gymcontrol_unsigned';
                try {
                    const cfgRes = await fetch(`/api/admin/cloudinary-config`);
                    if (cfgRes.ok) {
                        const cfgData = await cfgRes.json();
                        if (cfgData.cloud_name) cloudName = cfgData.cloud_name;
                        if (cfgData.upload_preset) uploadPreset = cfgData.upload_preset;
                    }
                } catch (e) {}

                const formData = new FormData();
                formData.append('file', file);
                formData.append('upload_preset', uploadPreset);

                const cRes = await fetch(`https://api.cloudinary.com/v1_1/${cloudName}/image/upload`, {
                    method: 'POST',
                    body: formData
                });

                if (!cRes.ok) {
                    const errData = await cRes.json().catch(() => ({}));
                    throw new Error(errData.error?.message || `HTTP ${cRes.status}`);
                }

                const cData = await cRes.json();
                const secureUrl = cData.secure_url;

                if (urlInput) urlInput.value = secureUrl;
                if (previewEl) previewEl.src = secureUrl;
                if (statusEl) statusEl.textContent = '✅ Subida completada a Cloudinary';
                showToast('Foto subida a Cloudinary exitosamente', 'success');
            } catch (err) {
                if (statusEl) statusEl.textContent = '❌ Error al subir imagen';
                showToast(`Fallo en subida a Cloudinary: ${err.message}`, 'error');
            }
        }

        async function testCurrentEditorProductOnTotem() {
            const slug = (document.getElementById('prod-edit-slug')?.value || '').trim();
            const name = (document.getElementById('prod-edit-nombre')?.value || '').trim();
            const price = (document.getElementById('prod-edit-precio')?.value || '0.00').trim();

            if (!slug) {
                showToast('Primero ingresa un nombre o slug para proyectar el producto', 'error');
                return;
            }
            showProductOnTotem(slug, name, price);
        }

        async function syncEditorProductRAG() {
            const prodId = document.getElementById('prod-edit-id')?.value;
            const name = document.getElementById('prod-edit-nombre')?.value || 'Producto';
            if (!prodId) {
                showToast('Primero debes guardar el producto para asignarle un ID antes de sincronizarlo', 'info');
                return;
            }
            const ragBadge = document.getElementById('prod-edit-rag-badge');
            try {
                showToast(`Sincronizando "${name}" con bot_rag_db...`, 'info');
                const res = await fetch(`/api/admin/products/${prodId}/sync-rag`, {
                    method: 'POST'
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

                if (ragBadge) {
                    ragBadge.className = 'badge-rag-synced';
                    ragBadge.textContent = '✔ Vectorizado en bot_rag_db';
                }
                showToast(`Vectores semánticos actualizados para "${name}"`, 'success');
                fetchMetrics();
            } catch (err) {
                showToast(`Error sincronizando RAG: ${err.message}`, 'error');
            }
        }

        async function handleProductEditorSubmit(e) {
            e.preventDefault();
            const spinners = document.querySelectorAll('.save-spinner');
            const labels = document.querySelectorAll('.save-btn-label');
            const btns = [document.getElementById('btn-save-product-top'), document.getElementById('btn-save-product-bottom')];

            const prodId = document.getElementById('prod-edit-id').value;
            const nombre = document.getElementById('prod-edit-nombre').value.trim();
            const slug = document.getElementById('prod-edit-slug').value.trim();
            const precio = parseFloat(document.getElementById('prod-edit-precio').value) || 0.0;
            const categoria = document.getElementById('prod-edit-categoria').value.trim() || 'General';
            const marca = document.getElementById('prod-edit-marca').value.trim();
            const descripcion = document.getElementById('prod-edit-descripcion').value.trim();
            const image_url = document.getElementById('prod-edit-image-url').value.trim();
            const has_variants = document.getElementById('prod-edit-has-variants').checked;

            const variants = [];
            if (has_variants) {
                const rows = document.querySelectorAll('#variants-edit-list .variant-item');
                rows.forEach(r => {
                    const vid = r.dataset.variantId ? parseInt(r.dataset.variantId) : null;
                    const sku = r.querySelector('.var-sku')?.value.trim() || null;
                    const stock = parseInt(r.querySelector('.var-stock')?.value) || 0;
                    const priceVal = r.querySelector('.var-price')?.value;
                    const price = priceVal !== '' && !isNaN(parseFloat(priceVal)) ? parseFloat(priceVal) : null;
                    const attrsStr = r.querySelector('.var-attrs')?.value.trim() || '';
                    const v_attrs = parseDisplayAttrs(attrsStr);

                    variants.push({
                        id: vid,
                        sku: sku,
                        stock: stock,
                        price: price,
                        variant_attributes: v_attrs
                    });
                });
            }

            const payload = {
                nombre: nombre,
                slug: slug,
                precio: precio,
                categoria: categoria,
                marca: marca,
                descripcion: descripcion,
                image_url: image_url || null,
                has_variants: has_variants,
                variants: variants
            };

            try {
                btns.forEach(b => { if (b) b.disabled = true; });
                spinners.forEach(s => s.style.display = 'inline-block');
                labels.forEach(l => l.textContent = 'Guardando & Sincronizando RAG...');

                const url = prodId
                    ? `/api/admin/products/${prodId}`
                    : `/api/admin/products`;
                const method = prodId ? 'PUT' : 'POST';

                const res = await fetch(url, {
                    method: method,
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });

                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

                showToast(data.message || 'Producto guardado y vectorizado en RAG', 'success');
                fetchMetrics();
                switchTab('products');
            } catch (err) {
                showToast(`Error al guardar: ${err.message}`, 'error');
            } finally {
                btns.forEach(b => { if (b) b.disabled = false; });
                spinners.forEach(s => s.style.display = 'none');
                labels.forEach(l => l.textContent = '💾 Guardar Cambios & Sincronizar RAG');
            }
        }

        async function deleteProductAction(productId, productName) {
            if (!confirm(`¿Estás seguro de eliminar el producto "${productName}" (ID #${productId})? Se eliminarán sus variantes y sus vectores en RAG.`)) {
                return;
            }

            try {
                const res = await fetch(`/api/admin/products/${productId}`, {
                    method: 'DELETE'
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

                showToast(data.message || 'Producto eliminado', 'success');
                fetchMetrics();
            } catch (err) {
                showToast(`Error eliminando producto: ${err.message}`, 'error');
            }
        }

        async function syncProductRAGAction(productId, productName) {
            try {
                showToast(`Sincronizando "${productName}" con bot_rag_db...`, 'info');
                const res = await fetch(`/api/admin/products/${productId}/sync-rag`, {
                    method: 'POST'
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);

                showToast(`Vectores semánticos actualizados para "${productName}"`, 'success');
                fetchMetrics();
            } catch (err) {
                showToast(`Error sincronizando RAG: ${err.message}`, 'error');
            }
        }

        // Revisar parámetro ?tab=... en la URL
        const urlParams = new URLSearchParams(window.location.search);
        const requestedTab = urlParams.get('tab');
        const requestedId = urlParams.get('id');
        if (requestedTab === 'product-edit') {
            openProductEditor(requestedId && requestedId !== 'new' ? requestedId : null);
        } else if (requestedTab && ['simulator', 'devices', 'sales', 'products', 'alerts'].includes(requestedTab)) {
            switchTab(requestedTab);
        }

        updateMuteButtonUi();
        fetchMetrics();
        connectWs();
        refreshByokStatus();
        setInterval(fetchMetrics, 8000);
