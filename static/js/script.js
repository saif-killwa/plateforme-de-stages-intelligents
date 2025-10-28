document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const resultsSection = document.getElementById('resultsSection');
    const loading = document.getElementById('loading');
    const errorDiv = document.getElementById('error');
    
    let selectedFile = null;

    // Gestion du drag and drop
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelection(files[0]);
        }
    });
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });
    
    analyzeBtn.addEventListener('click', analyzeImage);
    
    // Charger les statistiques au démarrage
    loadStats();
    
    function handleFileSelection(file) {
        if (!file.type.match('image.*')) {
            showError('Veuillez sélectionner une image valide');
            return;
        }
        
        selectedFile = file;
        analyzeBtn.disabled = false;
        
        // Afficher un aperçu
        const reader = new FileReader();
        reader.onload = function(e) {
            uploadArea.innerHTML = `
                <div class="upload-content">
                    <img src="${e.target.result}" style="max-width: 200px; max-height: 200px; border-radius: 5px;">
                    <p><strong>${file.name}</strong></p>
                    <p>📏 ${(file.size / 1024 / 1024).toFixed(2)} MB</p>
                    <p>🎯 Prêt pour l'analyse IA</p>
                </div>
            `;
        };
        reader.readAsDataURL(file);
    }
    
    function analyzeImage() {
        if (!selectedFile) return;
        
        loading.style.display = 'block';
        errorDiv.style.display = 'none';
        resultsSection.style.display = 'none';
        analyzeBtn.disabled = true;
        analyzeBtn.textContent = '🔄 Analyse en cours...';
        
        const formData = new FormData();
        formData.append('file', selectedFile);
        
        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            loading.style.display = 'none';
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'Analyser l\'image';
            
            if (data.success) {
                displayResults(data);
                // Recharger les stats après une nouvelle analyse
                loadStats();
            } else {
                showError(data.error || 'Une erreur est survenue');
            }
        })
        .catch(error => {
            loading.style.display = 'none';
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'Analyser l\'image';
            showError('Erreur de connexion: ' + error.message);
        });
    }
    
    function displayResults(data) {
        // Afficher les images
        document.getElementById('originalImage').src = data.original_image;
        document.getElementById('detectedImage').src = data.detected_image;
        document.getElementById('detectionCount').textContent = data.count;
        
        // Afficher le type de document avec style
        const docTypeElement = document.getElementById('documentType');
        if (data.document_type) {
            const docType = data.document_type;
            const typeDisplay = {
                'carte_identite': '🆔 CARTE D\'IDENTITÉ DÉTECTÉE',
                'document': '📄 DOCUMENT DÉTECTÉ', 
                'passeport': '🌍 PASSEPORT DÉTECTÉ',
                'permis_conduire': '🚗 PERMIS DE CONDUIRE DÉTECTÉ'
            };
            
            docTypeElement.textContent = typeDisplay[docType] || docType.toUpperCase() + ' DÉTECTÉ(E)';
            docTypeElement.className = 'document-type document-' + docType;
        }
        
        // Afficher les détections
        const detectionsList = document.getElementById('detectionsList');
        detectionsList.innerHTML = '';
        
        if (data.detections && data.detections.length > 0) {
            data.detections.forEach(detection => {
                const detectionItem = document.createElement('div');
                detectionItem.className = 'detection-item';
                
                // Gérer les différentes structures de données
                const className = detection.class_name || detection.class || 'inconnu';
                const confidence = detection.confidence || 0;
                const coordinates = detection.coordinates || [];
                const description = detection.description || '';
                
                // Barre de confiance visuelle
                const confidencePercent = (confidence * 100).toFixed(1);
                const confidenceWidth = Math.min(confidence * 100, 100);
                const confidenceColor = confidence > 0.8 ? '#27ae60' : confidence > 0.6 ? '#f39c12' : '#e74c3c';
                
                detectionItem.innerHTML = `
                    <div class="detection-header">
                        <strong class="detection-class">${className.toUpperCase()}</strong>
                        <span class="confidence-badge" style="background: ${confidenceColor}">
                            ${confidencePercent}%
                        </span>
                    </div>
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: ${confidenceWidth}%; background: ${confidenceColor};"></div>
                    </div>
                    <div class="detection-details">
                        <p class="detection-description">${description}</p>
                        <p class="detection-coordinates">
                            <strong>📍 Position:</strong> [${coordinates.map(coord => coord.toFixed(1)).join(', ')}]
                        </p>
                    </div>
                `;
                detectionsList.appendChild(detectionItem);
            });
            
            // Ajouter l'ID d'analyse si disponible
            if (data.analysis_id) {
                const analysisInfo = document.createElement('div');
                analysisInfo.className = 'analysis-info';
                analysisInfo.innerHTML = `
                    <div class="analysis-id">
                        <strong>📋 Analyse ID:</strong> #${data.analysis_id}
                        <span class="saved-badge">✅ Sauvegardée</span>
                    </div>
                    <div class="analysis-actions">
                        <a href="/analysis/${data.analysis_id}" target="_blank" class="details-link">
                            📊 Voir les détails
                        </a>
                        <a href="/history" target="_blank" class="history-link">
                            📈 Voir l'historique
                        </a>
                    </div>
                `;
                detectionsList.parentNode.insertBefore(analysisInfo, detectionsList);
            }
        } else {
            detectionsList.innerHTML = `
                <div class="no-detections">
                    <p>🔍 Aucune détection trouvée dans cette image</p>
                    <p class="suggestion">Essayez avec une image plus claire ou sous un autre angle</p>
                </div>
            `;
        }
        
        resultsSection.style.display = 'block';
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    function loadStats() {
        // Charger les statistiques depuis l'API
        fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateStatsDisplay(data.stats);
                }
            })
            .catch(error => {
                console.log('Erreur chargement stats:', error);
            });
    }
    
    function updateStatsDisplay(stats) {
        // Créer ou mettre à jour l'affichage des statistiques
        let statsContainer = document.getElementById('statsContainer');
        
        if (!statsContainer) {
            statsContainer = document.createElement('div');
            statsContainer.id = 'statsContainer';
            statsContainer.className = 'stats-container';
            
            // Insérer après le header
            const header = document.querySelector('header');
            header.parentNode.insertBefore(statsContainer, header.nextSibling);
        }
        
        statsContainer.innerHTML = `
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-number">${stats.total_analyses}</div>
                    <div class="stat-label">Analyses Total</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.average_confidence}%</div>
                    <div class="stat-label">Confiance Moyenne</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.recent_analyses_7_days}</div>
                    <div class="stat-label">7 derniers jours</div>
                </div>
                <div class="stat-card">
                    <div class="stat-distribution">
                        ${stats.type_distribution.map(type => `
                            <span class="type-tag type-${type.document_type}">
                                ${type.document_type}: ${type.count}
                            </span>
                        `).join('')}
                    </div>
                    <div class="stat-label">Répartition</div>
                </div>
            </div>
            <div class="stats-actions">
                <a href="/history" target="_blank" class="history-btn">
                    📊 Voir l'historique complet
                </a>
            </div>
        `;
    }
    
    function showError(message) {
        errorDiv.innerHTML = `
            <div class="error-content">
                <span class="error-icon">❌</span>
                <span class="error-message">${message}</span>
                <button class="error-close" onclick="this.parentElement.style.display='none'">×</button>
            </div>
        `;
        errorDiv.style.display = 'block';
        errorDiv.scrollIntoView({ behavior: 'smooth' });
        
        // Auto-masquer après 5 secondes
        setTimeout(() => {
            errorDiv.style.display = 'none';
        }, 5000);
    }
    
    // Navigation rapide vers l'historique
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'h') {
            e.preventDefault();
            window.open('/history', '_blank');
        }
    });
});