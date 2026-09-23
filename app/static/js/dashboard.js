document.addEventListener('DOMContentLoaded', () => {
    // Navigation / Tab System
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const tabTitle = document.getElementById('tab-title');
    const tabSubtitle = document.getElementById('tab-subtitle');

    const tabMeta = {
        'dashboard': { title: 'Sistem Telemetrisi', subtitle: 'Yerel Edge Cihaz Güç ve Kaynak Tüketim Analizleri' },
        'swarm': { title: 'Sürü Harp Simülatörü', subtitle: 'Yerel Edge AI Kararları ile Otonom Sürü İletişimi' },
        'health': { title: 'Sağlık ve Tanı', subtitle: 'Onkolojik Tarama ve Akıllı İlaç Keşfi Edge Analizi' },
        'education': { title: 'Kişiselleştirilmiş Eğitim', subtitle: 'Yerel Metriklerle Müfredat Adaptasyonu ve T3AI Entegrasyonu' },
        'federated': { title: 'Dağıtık Öğrenme Konsolu', subtitle: 'Privacy-Preserving Ağırlık Birleştirme (FedAvg) Yönetimi' },
        'security': { title: 'Siber Güvenlik & Veri Tabanı', subtitle: 'PQC İmza Doğrulama, Byzantine Defansı ve Yerel SQLite Denetimi' },
        'robotics': { title: 'Otonom Robotik & EKF Seyrüsefer', subtitle: 'Extended Kalman Filter ile Gürültülü Sensör Kestirimi ve PQC Tünelleme' },
        'energy': { title: 'Akıllı Mikroşebeke (Nizam-Energy)', subtitle: 'Milli Yenilenebilir Enerji Dağıtımı ve Siber-Fiziksel Savunma' },
        'cyber': { title: 'Siber Vatan (Nizam-Cyber)', subtitle: 'Tel Hızında Paket Denetimi ve Sıfır-Gün Tehdit Savunması' },
        'pruning': { title: 'Model Sıkıştırma ve Budama', subtitle: 'Edge ve Gömülü Çipler İçin Ağırlık Budama ve Seyreklik Analizi' },
        'privacy': { title: 'Diferansiyel Mahremiyet (DP-SGD)', subtitle: 'Matematiksel Epsilon Bütçesi ve Güvenli Hesaplama (SMP)' }
    };

    let roboticsInterval = null;

    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.getAttribute('data-tab');
            
            navButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(`tab-${tabName}`).classList.add('active');
            
            tabTitle.textContent = tabMeta[tabName].title;
            tabSubtitle.textContent = tabMeta[tabName].subtitle;

            // Trigger canvas animation only in swarm tab
            if (tabName === 'swarm') {
                startSwarmSim();
            } else {
                stopSwarmSim();
            }

            if (tabName === 'security') {
                fetchSecurityAudit();
            }

            if (tabName === 'robotics') {
                fetchRoboticsStep();
                if (!roboticsInterval) {
                    roboticsInterval = setInterval(fetchRoboticsStep, 1000);
                }
            } else {
                if (roboticsInterval) {
                    clearInterval(roboticsInterval);
                    roboticsInterval = null;
                }
            }
        });
    });

    // --- SYSTEM TELEMETRY POLLING & PROFILING ---
    const hwSelect = document.getElementById('hw-target-select');
    const quantSelect = document.getElementById('quant-mode-select');
    const paramInput = document.getElementById('param-size-input');

    function fetchTelemetry() {
        const hw = hwSelect ? hwSelect.value : 'Generic Mobile';
        const quant = quantSelect ? quantSelect.value : 'FP32';
        fetch(`/api/telemetry?hardware_target=${encodeURIComponent(hw)}&quantization_mode=${encodeURIComponent(quant)}`)
            .then(res => res.json())
            .then(data => {
                document.getElementById('real-ram').textContent = data.real_process_ram_mb;
                document.getElementById('real-cpu').textContent = Math.round(data.cpu_percent);
                document.getElementById('power-nizam').textContent = data.nizam_edge_simulated_power_w;
                document.getElementById('power-traditional').textContent = data.traditional_server_power_w;
                
                document.getElementById('runtime-nizam').textContent = data.runtime_nizam_hours + ' sa';
                document.getElementById('runtime-traditional').textContent = data.runtime_traditional_hours + ' sa';
                
                // Update battery display card value
                document.getElementById('battery-hours').textContent = data.runtime_nizam_hours;
            })
            .catch(err => console.error("Telemetry fetch error:", err));
    }

    function updateHardwareProfileStats() {
        const hw = hwSelect ? hwSelect.value : 'Generic Mobile';
        const quant = quantSelect ? quantSelect.value : 'FP32';
        const params = paramInput ? paramInput.value : 1000000;
        
        fetch(`/api/telemetry/profile?hardware_target=${encodeURIComponent(hw)}&quantization_mode=${encodeURIComponent(quant)}&params=${params}`)
            .then(res => res.json())
            .then(data => {
                document.getElementById('prof-latency').textContent = data.latency_ms + ' ms';
                document.getElementById('prof-memory').textContent = data.memory_mb + ' MB';
                document.getElementById('prof-power').textContent = data.power_w + ' W';
                document.getElementById('prof-energy').textContent = data.energy_joules + ' J';
            })
            .catch(err => console.error("Profile stats fetch error:", err));
    }
    
    if (hwSelect) hwSelect.addEventListener('change', () => { updateHardwareProfileStats(); fetchTelemetry(); });
    if (quantSelect) quantSelect.addEventListener('change', () => { updateHardwareProfileStats(); fetchTelemetry(); });
    if (paramInput) paramInput.addEventListener('input', updateHardwareProfileStats);

    // Initial run
    fetchTelemetry();
    updateHardwareProfileStats();
    setInterval(fetchTelemetry, 3000);


    // --- SWARM SIMULATION TACTICAL CANVAS ---
    const canvas = document.getElementById('swarm-canvas');
    const ctx = canvas.getContext('2d');
    let swarmInterval = null;
    let isJamming = false;

    function startSwarmSim() {
        if (swarmInterval) return;
        swarmInterval = setInterval(updateSwarmSimulation, 100); // 10 FPS
    }

    function stopSwarmSim() {
        if (swarmInterval) {
            clearInterval(swarmInterval);
            swarmInterval = null;
        }
    }

    function updateSwarmSimulation() {
        fetch('/api/swarm/step')
            .then(res => res.json())
            .then(data => {
                drawSwarm(data);
                updateSwarmUI(data);
            })
            .catch(err => console.error("Swarm update error:", err));
    }

    function drawSwarm(data) {
        // Clear canvas
        ctx.fillStyle = '#0b0c14';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw grid
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.02)';
        ctx.lineWidth = 1;
        for (let x = 0; x < canvas.width; x += 40) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, canvas.height);
            ctx.stroke();
        }
        for (let y = 0; y < canvas.height; y += 40) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(canvas.width, y);
            ctx.stroke();
        }

        // Draw Base (0, 0)
        ctx.strokeStyle = '#8e9bb3';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(20, 20, 10, 0, 2 * Math.PI);
        ctx.stroke();
        ctx.fillStyle = 'rgba(142, 155, 179, 0.2)';
        ctx.fill();

        // Draw Target Drone
        const target = data.target;
        ctx.shadowBlur = 15;
        ctx.shadowColor = '#f43f5e';
        ctx.fillStyle = '#f43f5e';
        ctx.beginPath();
        ctx.arc(target.x, target.y, 8, 0, 2 * Math.PI);
        ctx.fill();
        
        // Draw sensor radius boundary for target
        ctx.shadowBlur = 0;
        ctx.strokeStyle = 'rgba(244, 63, 94, 0.15)';
        ctx.beginPath();
        ctx.arc(target.x, target.y, 30, 0, 2 * Math.PI);
        ctx.stroke();

        // Draw Drones
        data.drones.forEach(drone => {
            // Velocity vector
            const isEvading = drone.action === 'Evade';
            const isCharging = drone.action === 'ReturnToBase';
            
            ctx.shadowBlur = 10;
            ctx.shadowColor = isEvading ? '#f59e0b' : isCharging ? '#a855f7' : '#00f2fe';
            ctx.fillStyle = isEvading ? '#f59e0b' : isCharging ? '#a855f7' : '#00f2fe';
            
            ctx.beginPath();
            ctx.arc(drone.x, drone.y, 6, 0, 2 * Math.PI);
            ctx.fill();
            
            // Draw connection line if close to target (assisting tracking)
            const dist = Math.hypot(target.x - drone.x, target.y - drone.y);
            if (dist < 120 && !data.jammed) {
                ctx.shadowBlur = 0;
                ctx.strokeStyle = 'rgba(0, 242, 254, 0.2)';
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(drone.x, drone.y);
                ctx.lineTo(target.x, target.y);
                ctx.stroke();
            }
        });
        
        // Reset shadow
        ctx.shadowBlur = 0;
    }

    function updateSwarmUI(data) {
        document.getElementById('swarm-status').textContent = data.jammed ? 'Karıştırma Engeli (Kaçış Modu)' : 'Aktif Kuşatma';
        document.getElementById('swarm-status').className = data.jammed ? 'text-amber' : 'text-cyan';
        
        document.getElementById('swarm-energy-nizam').textContent = data.summary_telemetry.total_nizam_energy_joules.toFixed(5) + ' J';
        document.getElementById('swarm-energy-trad').textContent = data.summary_telemetry.total_traditional_energy_joules.toFixed(5) + ' J';
        document.getElementById('swarm-gain').textContent = data.summary_telemetry.efficiency_gain_ratio + 'x';
        
        // Toggle Jamming btn active status
        const jamBtn = document.getElementById('toggle-jamming-btn');
        if (data.jammed) {
            jamBtn.classList.add('active');
            jamBtn.innerHTML = '<i class="fa-solid fa-tower-broadcast"></i> Elektronik Karıştırmayı Kapat';
        } else {
            jamBtn.classList.remove('active');
            jamBtn.innerHTML = '<i class="fa-solid fa-tower-broadcast"></i> Elektronik Karıştırma Başlat';
        }

        // Populate drone statuses table/list
        const listContainer = document.getElementById('drone-statuses');
        listContainer.innerHTML = '';
        data.drones.forEach(drone => {
            const row = document.createElement('div');
            row.className = 'drone-row';
            
            const badgeClass = drone.action === 'Evade' ? 'text-amber' : drone.action === 'ReturnToBase' ? 'text-violet' : 'text-cyan';
            
            row.innerHTML = `
                <span>Nizam-UAV-${drone.drone_id}</span>
                <span class="${badgeClass}">[${drone.action}]</span>
                <span>Pil: <strong>${drone.battery}%</strong></span>
            `;
            listContainer.appendChild(row);
        });
    }

    // Toggle jamming action
    document.getElementById('toggle-jamming-btn').addEventListener('click', () => {
        fetch('/api/swarm/toggle-jamming', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                isJamming = data.jamming_active;
            })
            .catch(err => console.error("Toggle jamming error:", err));
    });


    // --- HEALTH DIAGNOSTICS & DRUG SCREENING ---
    const healthForm = document.getElementById('health-form');
    const healthResultBox = document.getElementById('health-result-card');

    healthForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const area = document.getElementById('cell-area').value;
        const perimeter = document.getElementById('cell-perimeter').value;
        const texture = document.getElementById('cell-texture').value;
        const mitotic = document.getElementById('cell-mitotic').value;

        fetch('/api/diagnose', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ area, perimeter, texture, mitotic })
        })
        .then(res => res.json())
        .then(data => {
            healthResultBox.classList.remove('hide');
            const outputEl = document.getElementById('diagnose-output');
            outputEl.textContent = data.diagnosis;
            
            if (data.diagnosis === 'Malignant') {
                outputEl.className = 'text-rose';
                healthResultBox.style.borderColor = 'rgba(244, 63, 94, 0.3)';
                healthResultBox.style.background = 'rgba(244, 63, 94, 0.08)';
            } else {
                outputEl.className = 'text-emerald';
                healthResultBox.style.borderColor = 'rgba(16, 185, 129, 0.3)';
                healthResultBox.style.background = 'rgba(16, 185, 129, 0.08)';
            }
            
            document.getElementById('diagnose-conf').textContent = (data.confidence * 100).toFixed(0) + '%';
            
            const traditionalJ = data.telemetry.energy_traditional_joules;
            const nizamJ = data.telemetry.energy_nizam_joules;
            const savingsRatio = Math.round(traditionalJ / nizamJ);
            document.getElementById('diagnose-energy').textContent = savingsRatio.toLocaleString() + 'x Enerji Tasarrufu';
        })
        .catch(err => console.error("Diagnostics error:", err));
    });

    // Smart drug discovery click
    const screenDrugsBtn = document.getElementById('screen-drugs-btn');
    const drugsTableBody = document.querySelector('#drugs-table tbody');

    screenDrugsBtn.addEventListener('click', () => {
        drugsTableBody.innerHTML = '<tr><td colspan="4" class="text-center">Tarama yapılıyor (nicemlenmiş binary XNOR)...</td></tr>';
        
        fetch('/api/screen-drugs')
            .then(res => res.json())
            .then(data => {
                drugsTableBody.innerHTML = '';
                data.candidates.forEach(cand => {
                    const row = document.createElement('tr');
                    
                    const badgeClass = cand.potency_match === 'High' ? 'high' : cand.potency_match === 'Medium' ? 'medium' : 'low';
                    const badgeText = cand.potency_match === 'High' ? 'Yüksek' : cand.potency_match === 'Medium' ? 'Orta' : 'Düşük';
                    
                    row.innerHTML = `
                        <td><strong>${cand.compound_id}</strong></td>
                        <td>${cand.float_similarity}</td>
                        <td class="text-cyan">${cand.binary_similarity_score}</td>
                        <td><span class="badge-pill ${badgeClass}">${badgeText}</span></td>
                    `;
                    drugsTableBody.appendChild(row);
                });
            })
            .catch(err => {
                console.error("Drug screen error:", err);
                drugsTableBody.innerHTML = '<tr><td colspan="4" class="text-center text-rose">Hata oluştu.</td></tr>';
            });
    });


    // --- PERSONALIZED EDUCATION ---
    // Update range labels on slide
    const ranges = ['std-attention', 'std-math', 'std-science', 'std-fatigue'];
    ranges.forEach(id => {
        const slider = document.getElementById(id);
        const label = document.getElementById(`${id}-val`);
        slider.addEventListener('input', () => {
            label.textContent = slider.value + (id.includes('attention') || id.includes('fatigue') ? '%' : '');
        });
    });

    const eduForm = document.getElementById('education-form');
    const chatDisplay = document.getElementById('chat-display');

    eduForm.addEventListener('submit', (e) => {
        e.preventDefault();
        
        const attention = document.getElementById('std-attention').value;
        const math = document.getElementById('std-math').value;
        const science = document.getElementById('std-science').value;
        const fatigue = document.getElementById('std-fatigue').value;
        
        // Add user bubble showing state
        appendChatBubble(`Öğrenci Profili Değerlendiriliyor: Dikkat: ${attention}%, Mat: ${math}, Fen: ${science}, Yorgunluk: ${fatigue}%`, 'user');
        
        fetch('/api/education/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ attention, math, science, fatigue })
        })
        .then(res => res.json())
        .then(data => {
            const recommendedModeTR = data.recommended_mode === 'ChallengeMode' ? 'Zorlayıcı Mod (İleri Seviye)' : data.recommended_mode === 'ReinforceMode' ? 'Pekiştirme Modu (Orta Seviye)' : 'Tekrar Modu (Başlangıç Seviyesi)';
            
            let answer = `<strong>Tavsiye Edilen Eğitim Modu:</strong> <span class="text-emerald">${recommendedModeTR}</span> (Güven: ${(data.confidence*100).toFixed(0)}%)<br><br>`;
            answer += `<strong>Hedef Soru Şablonu:</strong> <em>"${data.original_question}"</em><br><br>`;
            answer += `<strong>T3AI Tarafından Üretilen Türkçe Açıklama:</strong><br>${data.t3ai_prompt_enriched || data.t3ai_enriched_prompt}`;
            
            appendChatBubble(answer, 'bot');
        })
        .catch(err => console.error("Education chat error:", err));
    });

    // Custom chat query
    const customChatInput = document.getElementById('custom-t3ai-input');
    const customChatBtn = document.getElementById('custom-t3ai-btn');

    function sendCustomT3AIQuery() {
        const text = customChatInput.value.trim();
        if (!text) return;
        
        appendChatBubble(text, 'user');
        customChatInput.value = '';
        
        fetch('/api/t3ai-chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: text })
        })
        .then(res => res.json())
        .then(data => {
            appendChatBubble(data.choices[0].text, 'bot');
        })
        .catch(err => console.error("T3AI direct query error:", err));
    }

    customChatBtn.addEventListener('click', sendCustomT3AIQuery);
    customChatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') sendCustomT3AIQuery();
    });

    function appendChatBubble(content, sender) {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${sender}`;
        bubble.innerHTML = `<p>${content}</p>`;
        chatDisplay.appendChild(bubble);
        chatDisplay.scrollTop = chatDisplay.scrollHeight;
    }


    // --- FEDERATED LEARNING ROUNDS ---
    // --- FEDERATED LEARNING ROUNDS & BYZANTINE CONFIG ---
    const byzantineModeSelect = document.getElementById('fl-byzantine-mode');
    if (byzantineModeSelect) {
        byzantineModeSelect.addEventListener('change', () => {
            const filterType = byzantineModeSelect.value;
            fetch('/api/federated/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ filter_type: filterType })
            })
            .then(res => res.json())
            .then(data => {
                const secStatus = document.getElementById('byzantine-status');
                if (secStatus) secStatus.textContent = filterType.toUpperCase();
                fetchSecurityAudit();
            })
            .catch(err => console.error("Byzantine config error:", err));
        });
    }

    const flRoundBtn = document.getElementById('fl-round-btn');
    const flRoundCount = document.getElementById('fl-round-count');
    const flWeightNorm = document.getElementById('fl-weight-norm');
    const flPrivacy = document.getElementById('fl-privacy');
    const socialPostsContainer = document.getElementById('social-posts');
    
    let currentRound = 0;

    flRoundBtn.addEventListener('click', () => {
        currentRound++;
        
        // Add animated updating status to node boxes
        const nodes = ['Tubitak-Node', 'Aselsan-Node', 'Havelsan-Node', 'Roketsan-Node'];
        nodes.forEach(nodeId => {
            const el = document.getElementById(`node-${nodeId}`);
            if (el) el.classList.add('updating');
        });
        
        flRoundBtn.disabled = true;
        flRoundBtn.textContent = 'FedAvg Parametreleri Toplanıyor...';
        
        fetch('/api/federated/step', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ round: currentRound })
        })
        .then(res => res.json())
        .then(data => {
            setTimeout(() => { // Add visual delay to show animation
                nodes.forEach(nodeId => {
                    const el = document.getElementById(`node-${nodeId}`);
                    if (el) el.classList.remove('updating');
                });
                
                flRoundBtn.disabled = false;
                flRoundBtn.innerHTML = '<i class="fa-solid fa-rotate"></i> Federated Averaging (FedAvg) Yuvarlağı Çalıştır';
                
                flRoundCount.textContent = currentRound;
                flWeightNorm.textContent = data.weights_norm;
                flPrivacy.textContent = data.privacy;
                
                // Update En Sosyal feed
                if (data.recent_social_posts && data.recent_social_posts.length > 0) {
                    socialPostsContainer.innerHTML = '';
                    data.recent_social_posts.reverse().forEach(post => {
                        const item = document.createElement('div');
                        item.className = 'post-item';
                        item.innerHTML = `
                            <div class="post-header">
                                <span class="post-author"><i class="fa-solid fa-seedling"></i> @${post.author}</span>
                                <span class="text-secondary">${new Date(post.timestamp * 1000).toLocaleTimeString()}</span>
                            </div>
                            <strong>${post.title}</strong>
                            <p>${post.content}</p>
                        `;
                        socialPostsContainer.appendChild(item);
                    });
                }
            }, 1200); // 1.2s delay for animation
        })
        .catch(err => {
            console.error("FL error:", err);
            nodes.forEach(nodeId => {
                const el = document.getElementById(`node-${nodeId}`);
                if (el) el.classList.remove('updating');
            });
            flRoundBtn.disabled = false;
            flRoundBtn.innerHTML = '<i class="fa-solid fa-rotate"></i> Hata Oluştu - Yeniden Dene';
        });
    });


    // --- KURE SEARCH DICTIONARY DIALOG ---
    const kureQueryInput = document.getElementById('kure-query-input');
    const kureSearchBtn = document.getElementById('kure-search-btn');
    const kureModal = document.getElementById('kure-modal');
    const closeModalBtn = document.getElementById('close-modal-btn');

    function searchKure() {
        const text = kureQueryInput.value.trim();
        if (!text) return;
        
        fetch(`/api/query-kure?keyword=${encodeURIComponent(text)}`)
            .then(res => res.json())
            .then(data => {
                document.getElementById('modal-keyword').textContent = data.keyword;
                document.getElementById('modal-fact').textContent = data.fact;
                document.getElementById('modal-source').textContent = data.source;
                document.getElementById('modal-date').textContent = data.last_updated || 'Güncel Veri';
                
                kureModal.classList.remove('hide');
            })
            .catch(err => console.error("Küre query error:", err));
    }

    kureSearchBtn.addEventListener('click', searchKure);
    kureQueryInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') searchKure();
    });

    closeModalBtn.addEventListener('click', () => {
        kureModal.classList.add('hide');
    });

    // Close modal if clicked outside content
    window.addEventListener('click', (e) => {
        if (e.target === kureModal) {
            kureModal.classList.add('hide');
        }
    });


    // --- SECURITY AUDIT & DATABASE LOGS ---
    function fetchSecurityAudit() {
        fetch('/api/security/audit')
            .then(res => res.json())
            .then(data => {
                const tbody = document.querySelector('#security-audit-table tbody');
                tbody.innerHTML = '';
                
                const totalRecords = (data.summary.telemetry_records + data.summary.federated_rounds + data.summary.health_diagnoses + data.summary.security_events);
                document.getElementById('db-records-count').textContent = totalRecords.toLocaleString();
                
                if (!data.audit_logs || data.audit_logs.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="5" class="text-center">Henüz olay kaydı yok.</td></tr>';
                    return;
                }

                data.audit_logs.forEach(log => {
                    const row = document.createElement('tr');
                    const statusClass = log.status === 'SUCCESS' || log.status === 'NORMAL' ? 'high' : log.status === 'REJECTED' ? 'low' : 'medium';
                    
                    row.innerHTML = `
                        <td>${log.timestamp}</td>
                        <td><strong>${log.event_type}</strong></td>
                        <td>${log.node_id}</td>
                        <td><span class="badge-pill ${statusClass}">${log.status}</span></td>
                        <td>${log.details}</td>
                    `;
                    tbody.appendChild(row);
                });
            })
            .catch(err => console.error("Security audit fetch error:", err));
    }


    // --- AUTONOMOUS ROBOTICS & EKF NAVIGATION ---
    function fetchRoboticsStep() {
        fetch('/api/robotics/step')
            .then(res => res.json())
            .then(data => {
                document.getElementById('ekf-error-val').textContent = data.ekf_error_m;
                document.getElementById('gps-error-val').textContent = data.gps_jammed ? 'Sinyal Yok (EW)' : (data.gps_spoofed ? 'Sahte GPS (Saldırı)' : data.raw_gps_error_m);
                document.getElementById('ekf-uncertainty-val').textContent = data.uncertainty_m;
                
                document.getElementById('robot-true-pos').textContent = `X: ${data.true_position.x}, Y: ${data.true_position.y}`;
                document.getElementById('robot-ekf-pos').textContent = `X: ${data.ekf_estimated.x}, Y: ${data.ekf_estimated.y}`;
                
                const statusEl = document.getElementById('robot-gps-status');
                if (data.gps_jammed) {
                    statusEl.textContent = 'GPS Kesintisi (Ölü Seyir - INS Modu)';
                    statusEl.className = 'text-amber';
                } else if (data.gps_spoofed) {
                    statusEl.textContent = 'GPS Sinyali Var (Saldırı Altında)';
                    statusEl.className = 'text-rose';
                } else {
                    statusEl.textContent = 'Aktif (Sinyal Güçlü & EKF Güncelleniyor)';
                    statusEl.className = 'text-cyan';
                }

                const antiSpoofEl = document.getElementById('robot-anti-spoof-status');
                if (antiSpoofEl) {
                    if (data.spoofing_detected) {
                        antiSpoofEl.textContent = 'SALDIRI ENGELLENDİ! (Konum Doğrulanamadı)';
                        antiSpoofEl.className = 'text-rose';
                    } else {
                        antiSpoofEl.textContent = 'Doğrulandı (Güvenli)';
                        antiSpoofEl.className = 'text-emerald';
                    }
                }
            })
            .catch(err => console.error("Robotics step error:", err));
    }

    const toggleRoboticsGpsBtn = document.getElementById('toggle-robotics-gps-btn');
    if (toggleRoboticsGpsBtn) {
        toggleRoboticsGpsBtn.addEventListener('click', () => {
            fetch('/api/robotics/toggle-gps-jamming', { method: 'POST' })
                .then(res => res.json())
                .then(data => {
                    if (data.gps_jammed) {
                        toggleRoboticsGpsBtn.classList.add('active');
                        toggleRoboticsGpsBtn.innerHTML = '<i class="fa-solid fa-satellite-dish"></i> GPS Kesintisini Kaldır';
                    } else {
                        toggleRoboticsGpsBtn.classList.remove('active');
                        toggleRoboticsGpsBtn.innerHTML = '<i class="fa-solid fa-satellite-dish"></i> GPS Kesintisi (EW Jamming) Oluştur';
                    }
                    fetchRoboticsStep();
                })
                .catch(err => console.error("Toggle GPS error:", err));
        });
    }

    const toggleRoboticsSpoofBtn = document.getElementById('toggle-robotics-spoofing-btn');
    if (toggleRoboticsSpoofBtn) {
        toggleRoboticsSpoofBtn.addEventListener('click', () => {
            fetch('/api/robotics/toggle-gps-spoofing', { method: 'POST' })
                .then(res => res.json())
                .then(data => {
                    if (data.gps_spoofed) {
                        toggleRoboticsSpoofBtn.classList.add('active');
                        toggleRoboticsSpoofBtn.innerHTML = '<i class="fa-solid fa-satellite"></i> GPS Spoofing Saldırısını Kapat';
                    } else {
                        toggleRoboticsSpoofBtn.classList.remove('active');
                        toggleRoboticsSpoofBtn.innerHTML = '<i class="fa-solid fa-satellite"></i> GPS Spoofing Saldırısı Yap';
                    }
                    fetchRoboticsStep();
                })
                .catch(err => console.error("Toggle GPS spoofing error:", err));
        });
    }

    const runPqcTunnelBtn = document.getElementById('run-pqc-tunnel-btn');
    const pqcConsoleDisplay = document.getElementById('pqc-console-display');
    if (runPqcTunnelBtn) {
        runPqcTunnelBtn.addEventListener('click', () => {
            fetch('/api/pqc/test-tunnel', { method: 'POST' })
                .then(res => res.json())
                .then(data => {
                    const pkt = data.packet;
                    let log = `<strong>PQC Kyber/Dilithium Tünel Testi:</strong> <span class="text-emerald">BAŞARILI</span><br><br>`;
                    log += `<strong>Gönderici:</strong> ${pkt.sender} ➔ <strong>Alıcı:</strong> ${pkt.receiver}<br>`;
                    log += `<strong>KEM:</strong> ${pkt.kem} | <strong>İmza:</strong> ${pkt.sig}<br>`;
                    log += `<strong>Şifreli Paket:</strong> <span class="text-cyan">${pkt.ciphertext.substring(0, 32)}...</span><br>`;
                    log += `<strong>Doğrulanan Özgün Veri:</strong> ${JSON.stringify(data.decrypted_payload)}`;
                    
                    pqcConsoleDisplay.innerHTML = `<div class="chat-bubble bot"><p>${log}</p></div>`;
                })
                .catch(err => console.error("PQC Tunnel test error:", err));
        });
    }

    // --- TAB 8: SMART ENERGY MICROGRID HANDLERS ---
    const stepEnergyBtn = document.getElementById('step-energy-btn');
    const toggleEnergyFdiBtn = document.getElementById('toggle-energy-fdi-btn');

    function fetchEnergyStep() {
        fetch('/api/energy/step')
            .then(res => res.json())
            .then(data => {
                document.getElementById('energy-freq-val').textContent = data.grid_frequency_hz;
                document.getElementById('energy-gen-val').textContent = data.total_generation_kw;
                document.getElementById('energy-demand-val').textContent = data.total_demand_kw;
                document.getElementById('energy-soc-val').textContent = data.battery_soc_pct;
                document.getElementById('energy-battery-action').textContent = data.battery_action;
                document.getElementById('energy-self-sufficiency').textContent = `%${data.self_sufficiency_pct}`;
                document.getElementById('energy-carbon-saved').textContent = `${data.carbon_saved_kg} kg`;

                const fdiStatus = document.getElementById('energy-fdi-status');
                if (data.fdi_attack_active) {
                    fdiStatus.textContent = "AKTİF (Siber Saldırı Algılandı!)";
                    fdiStatus.className = "text-rose";
                } else {
                    fdiStatus.textContent = "Pasif (Normal Şebeke)";
                    fdiStatus.className = "text-emerald";
                }
            })
            .catch(err => console.error("Energy step error:", err));
    }

    if (stepEnergyBtn) stepEnergyBtn.addEventListener('click', fetchEnergyStep);
    if (toggleEnergyFdiBtn) {
        toggleEnergyFdiBtn.addEventListener('click', () => {
            fetch('/api/energy/toggle-fdi', { method: 'POST' })
                .then(res => res.json())
                .then(data => {
                    if (data.fdi_active) {
                        toggleEnergyFdiBtn.classList.add('active');
                        toggleEnergyFdiBtn.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> FDI Saldırısını Kapat';
                    } else {
                        toggleEnergyFdiBtn.classList.remove('active');
                        toggleEnergyFdiBtn.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> FDI Siber Saldırı Enjekte Et';
                    }
                    fetchEnergyStep();
                })
                .catch(err => console.error("Toggle FDI error:", err));
        });
    }

    // --- TAB 9: CYBER DEFENSE HANDLERS ---
    const cyberInspectCleanBtn = document.getElementById('cyber-inspect-clean-btn');
    const cyberInjectDdosBtn = document.getElementById('cyber-inject-ddos-btn');
    const cyberInjectExfilBtn = document.getElementById('cyber-inject-exfil-btn');
    const cyberAlertsDisplay = document.getElementById('cyber-alerts-display');

    function runCyberInspection(injectAttack = null) {
        fetch('/api/cyber/inspect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ packet_count: 10, inject_attack: injectAttack })
        })
            .then(res => res.json())
            .then(data => {
                document.getElementById('cyber-packets-count').textContent = data.total_inspected_lifetime;
                document.getElementById('cyber-threats-count').textContent = data.total_blocked_lifetime;
                document.getElementById('cyber-latency-val').textContent = data.wire_speed_latency_us;

                let html = '';
                if (data.threats_list && data.threats_list.length > 0) {
                    data.threats_list.forEach(t => {
                        html += `<div class="chat-bubble bot" style="border-left: 3px solid #f43f5e; margin-bottom: 8px;">
                            <p><strong class="text-rose">[TEHDİT ENGELLENDİ] ${t.packet_id}</strong> - Tür: <span class="text-amber">${t.threat_type}</span> | Güven: %${Math.round(t.confidence*100)}<br>
                            <small class="text-cyan">${t.countermeasure}</small></p>
                        </div>`;
                    });
                } else {
                    html = `<div class="chat-bubble bot"><p class="text-emerald"><i class="fa-solid fa-circle-check"></i> İncelenen 10 ağ paketi temiz. Herhangi bir anomali tespit edilmedi.</p></div>`;
                }
                cyberAlertsDisplay.innerHTML = html;
            })
            .catch(err => console.error("Cyber inspect error:", err));
    }

    if (cyberInspectCleanBtn) cyberInspectCleanBtn.addEventListener('click', () => runCyberInspection(null));
    if (cyberInjectDdosBtn) cyberInjectDdosBtn.addEventListener('click', () => runCyberInspection("DDOS_SYN_FLOOD"));
    if (cyberInjectExfilBtn) cyberInjectExfilBtn.addEventListener('click', () => runCyberInspection("DATA_EXFILTRATION"));

    // --- TAB 10: MODEL PRUNING & COMPRESSION HANDLERS ---
    const pruneSlider = document.getElementById('prune-slider');
    const pruneSliderLabel = document.getElementById('prune-slider-label');
    const runPruneBtn = document.getElementById('run-prune-btn');

    if (pruneSlider && pruneSliderLabel) {
        pruneSlider.addEventListener('input', () => {
            pruneSliderLabel.textContent = `${pruneSlider.value}%`;
        });
    }

    if (runPruneBtn) {
        runPruneBtn.addEventListener('click', () => {
            const targetSp = parseFloat(pruneSlider ? pruneSlider.value : 50) / 100.0;
            fetch('/api/pruning/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ sparsity_target: targetSp, matrix_size: 256 })
            })
                .then(res => res.json())
                .then(data => {
                    const an = data.analysis;
                    document.getElementById('prune-sparsity-val').textContent = `%${an.sparsity_percentage}`;
                    document.getElementById('prune-flops-val').textContent = `%${an.estimated_flops_reduction_pct}`;
                    document.getElementById('prune-mcu-val').textContent = an.microcontroller_friendly ? "HAZIR (Uyumlu)" : "YÜKSEK";
                    
                    const mem = an.memory_footprint_kb;
                    document.getElementById('mem-fp32').textContent = `${mem.fp32} KB`;
                    document.getElementById('mem-csr').textContent = `${mem.sparse_csr} KB`;
                    document.getElementById('mem-int8').textContent = `${mem.int8} KB`;
                    document.getElementById('mem-int4').textContent = `${mem.int4} KB`;
                })
                .catch(err => console.error("Pruning error:", err));
        });
    }

    // --- TAB 11: DIFFERENTIAL PRIVACY HANDLERS ---
    const applyDpBtn = document.getElementById('apply-dp-btn');
    const dpMechanismSelect = document.getElementById('dp-mechanism-select');
    const dpEpsInput = document.getElementById('dp-eps-input');

    function fetchPrivacyStatus() {
        fetch('/api/privacy/status')
            .then(res => res.json())
            .then(data => {
                document.getElementById('dp-max-eps').textContent = data.max_epsilon;
                document.getElementById('dp-spent-eps').textContent = data.spent_epsilon;
                document.getElementById('dp-rating').textContent = data.privacy_guarantee_rating;
            })
            .catch(err => console.error("Privacy status error:", err));
    }

    if (applyDpBtn) {
        applyDpBtn.addEventListener('click', () => {
            const mech = dpMechanismSelect ? dpMechanismSelect.value : 'Laplace';
            const eps = parseFloat(dpEpsInput ? dpEpsInput.value : 0.5);
            fetch('/api/privacy/apply-dp', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ mechanism: mech, epsilon: eps })
            })
                .then(res => res.json())
                .then(data => {
                    const rep = data.privacy_report;
                    document.getElementById('dp-max-eps').textContent = rep.max_epsilon;
                    document.getElementById('dp-spent-eps').textContent = rep.spent_epsilon;
                    document.getElementById('dp-rating').textContent = rep.privacy_guarantee_rating;
                })
                .catch(err => console.error("Apply DP error:", err));
        });
    }

});
