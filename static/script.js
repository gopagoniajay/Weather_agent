document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('search-form');
    const input = document.getElementById('location-input');
    const searchBtn = document.getElementById('search-btn');
    const btnText = searchBtn.querySelector('.btn-text');
    const btnIcon = searchBtn.querySelector('.fa-magnifying-glass');
    const loader = searchBtn.querySelector('.loader-spinner');
    const errorMsg = document.getElementById('error-message');
    const dashboard = document.getElementById('results-dashboard');

    // Pinned Cities Elements
    const pinBtn = document.getElementById('pin-btn');
    const pinnedSection = document.getElementById('pinned-cities-section');
    const pinnedGrid = document.getElementById('pinned-grid');
    const nextRefreshTime = document.getElementById('next-refresh-time');

    // Dropdown Elements
    const dropdownForm = document.getElementById('dropdown-form');
    const stateSelect = document.getElementById('state-select');
    const citySelect = document.getElementById('city-select');
    const dropdownBtn = document.getElementById('dropdown-search-btn');

    let currentCityData = null;
    let pinnedCities = [];
    let refreshInterval = null;
    let nextRefreshTimestamp = 0;

    // Initialize
    populateStates();
    loadPinnedCities().then(() => {
        renderPinnedCities();
        startAutoRefresh(10); // 10 minutes
    });

    // Dropdown Logic via API
    async function populateStates() {
        try {
            stateSelect.innerHTML = '<option value="" disabled selected>Loading States...</option>';
            const res = await fetch('https://countriesnow.space/api/v0.1/countries/states', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ country: 'India' })
            });
            const data = await res.json();

            stateSelect.innerHTML = '<option value="" disabled selected>Select Indian State</option>';
            if (!data.error) {
                // Sort states alphabetically
                data.data.states.sort((a, b) => a.name.localeCompare(b.name)).forEach(stateObj => {
                    const option = document.createElement('option');
                    option.value = stateObj.name;
                    option.textContent = stateObj.name;
                    stateSelect.appendChild(option);
                });
            }
        } catch (err) {
            console.error('Failed to load states:', err);
            stateSelect.innerHTML = '<option value="" disabled selected>Error Loading States</option>';
        }
    }

    stateSelect.addEventListener('change', async (e) => {
        const state = e.target.value;
        citySelect.innerHTML = '<option value="" disabled selected>Loading Cities...</option>';
        citySelect.disabled = true;
        dropdownBtn.disabled = true;

        if (state) {
            try {
                const res = await fetch('https://countriesnow.space/api/v0.1/countries/state/cities', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ country: 'India', state: state })
                });
                const data = await res.json();

                citySelect.innerHTML = '<option value="" disabled selected>Select City</option>';
                if (!data.error && data.data.length > 0) {
                    data.data.sort((a, b) => a.localeCompare(b)).forEach(city => {
                        const option = document.createElement('option');
                        option.value = city;
                        option.textContent = city;
                        citySelect.appendChild(option);
                    });
                    citySelect.disabled = false;
                } else {
                    citySelect.innerHTML = '<option value="" disabled selected>No Cities Found</option>';
                }
            } catch (err) {
                console.error('Failed to load cities:', err);
                citySelect.innerHTML = '<option value="" disabled selected>Error Loading Cities</option>';
            }
        }
    });

    citySelect.addEventListener('change', (e) => {
        dropdownBtn.disabled = !e.target.value;
    });

    dropdownForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const selectedCity = citySelect.value;
        if (selectedCity) {
            input.value = selectedCity;
            // Native click triggers the search form perfectly
            searchBtn.click();
        }
    });

    // Main Search Logic
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const location = input.value.trim();
        if (!location) return;

        // UI Loading State
        btnText.classList.add('hidden');
        btnIcon.classList.add('hidden');
        loader.classList.remove('hidden');
        searchBtn.disabled = true;
        errorMsg.classList.add('hidden');
        dashboard.classList.add('hidden');

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ location: location })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to fetch data');
            }

            updateDashboard(data);

            // Smooth reveal
            setTimeout(() => {
                dashboard.classList.remove('hidden');
                dashboard.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }, 100);

        } catch (error) {
            errorMsg.textContent = error.message;
            errorMsg.classList.remove('hidden');
        } finally {
            // Restore button
            btnText.classList.remove('hidden');
            btnIcon.classList.remove('hidden');
            loader.classList.add('hidden');
            searchBtn.disabled = false;
        }
    });

    pinBtn.addEventListener('click', () => {
        if (!currentCityData) return;

        const locName = currentCityData.location;
        const index = pinnedCities.findIndex(c => c.location === locName);

        if (index >= 0) {
            // Unpin
            pinnedCities.splice(index, 1);
        } else {
            // Pin
            pinnedCities.push({
                location: locName,
                data: currentCityData
            });
        }

        savePinnedCities();
        renderPinnedCities();
        updatePinButtonState();
    });

    function updateDashboard(data) {
        currentCityData = data;
        // Location Info
        document.getElementById('display-location').textContent = `${data.location}${data.country ? ', ' + data.country : ''}`;

        // Setup Threat Level based on anomaly and severity
        let threatLevel = 'safe';
        if (data.anomaly) {
            threatLevel = data.severity === 'High' ? 'danger' : 'warning';
        } else if (data.seismic && data.seismic.length > 0) {
            // Check if any quake is > 5.0
            const maxMag = Math.max(...data.seismic.map(q => q.mag));
            if (maxMag >= 5.0) threatLevel = 'danger';
            else if (maxMag >= 4.0) threatLevel = 'warning';
        }

        const badge = document.getElementById('threat-badge');
        const icon = document.getElementById('status-icon');
        const title = document.getElementById('status-title');
        const desc = document.getElementById('status-desc');
        const panel = document.getElementById('status-panel');

        // Reset classes
        badge.className = 'badge';
        icon.className = 'status-icon';
        icon.innerHTML = '';
        panel.style.borderColor = 'rgba(255, 255, 255, 0.1)';

        if (threatLevel === 'safe') {
            badge.classList.add('safe');
            badge.textContent = 'Safe';
            icon.classList.add('safe');
            icon.innerHTML = '<i class="fa-solid fa-shield-check"></i>';
            title.textContent = 'Stable Conditions';
            desc.textContent = 'No significant anomalies detected in weather or seismic data. Conditions are optimal.';
        } else if (threatLevel === 'warning') {
            badge.classList.add('warning');
            badge.textContent = 'Elevated Risk';
            icon.classList.add('warning');
            icon.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i>';
            title.textContent = 'Anomalies Detected';
            desc.textContent = 'Unusual conditions have been flagged. Monitor local advisories closely.';
            panel.style.borderColor = 'rgba(245, 158, 11, 0.5)';
        } else {
            badge.classList.add('danger');
            badge.textContent = 'Critical Alert';
            icon.classList.add('danger');
            icon.innerHTML = '<i class="fa-solid fa-radiation"></i>';
            title.textContent = 'High Severity Threat';
            desc.textContent = 'Extreme anomalies detected! Immediate precautions are recommended. Follow official emergency broadcast instructions.';
            panel.style.borderColor = 'rgba(239, 68, 68, 0.5)';
        }

        // Weather Data
        document.getElementById('w-condition').textContent = data.weather.condition || '--';
        document.getElementById('w-temp').textContent = data.weather.temp != null ? `${data.weather.temp} °C` : '-- °C';
        document.getElementById('w-wind').textContent = data.weather.wind != null ? `${data.weather.wind} km/h` : '-- km/h';
        document.getElementById('w-humidity').textContent = data.weather.humidity != null ? `${data.weather.humidity} %` : '-- %';

        // Seismic Data
        const seismicList = document.getElementById('seismic-list');
        seismicList.innerHTML = '';
        if (data.seismic && data.seismic.length > 0) {
            data.seismic.forEach(quake => {
                const isHigh = quake.mag >= 5.0;
                seismicList.innerHTML += `
                    <div class="quake-item ${isHigh ? 'high' : ''}">
                        <div class="quake-mag">M ${quake.mag}</div>
                        <div class="quake-place">${quake.place}</div>
                    </div>
                `;
            });
        } else {
            seismicList.innerHTML = '<div class="no-data">No significant seismic activity detected in the last 24h.</div>';
        }

        // AI Models Data
        const mAnomaly = document.getElementById('m-anomaly');
        const mSeverity = document.getElementById('m-severity');

        mAnomaly.textContent = data.anomaly ? 'Detected' : 'Normal';
        mAnomaly.style.color = data.anomaly ? 'var(--warning)' : 'var(--safe)';

        mSeverity.textContent = data.anomaly ? data.severity : '--';
        if (data.severity === 'High') mSeverity.style.color = 'var(--danger)';
        else mSeverity.style.color = 'inherit';

        updatePinButtonState();
    }

    function updatePinButtonState() {
        if (!currentCityData) return;

        const isPinned = pinnedCities.some(c => c.location === currentCityData.location);
        if (isPinned) {
            pinBtn.classList.add('active');
            pinBtn.innerHTML = '<i class="fa-solid fa-thumbtack-slash"></i> Pinned';
        } else {
            pinBtn.classList.remove('active');
            pinBtn.innerHTML = '<i class="fa-solid fa-thumbtack"></i> Pin';
        }
    }

    function savePinnedCities() {
        fetch('/api/pins', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(pinnedCities)
        }).catch(err => console.error('Error saving pins:', err));
    }

    async function loadPinnedCities() {
        try {
            const res = await fetch('/api/pins');
            if (res.ok) {
                pinnedCities = await res.json();
            }
        } catch (err) {
            console.error('Error loading pins:', err);
        }
    }

    function renderPinnedCities() {
        if (pinnedCities.length === 0) {
            pinnedSection.classList.add('hidden');
            return;
        }

        pinnedSection.classList.remove('hidden');
        pinnedGrid.innerHTML = '';

        pinnedCities.forEach(city => {
            const data = city.data;

            let threatLevel = 'safe';
            let stateClass = '';

            if (data.anomaly) {
                threatLevel = data.severity === 'High' ? 'High Threat' : 'Elevated Risk';
                stateClass = data.severity === 'High' ? 'danger-state' : 'warning-state';
            } else if (data.seismic && data.seismic.length > 0) {
                const maxMag = Math.max(...data.seismic.map(q => q.mag));
                if (maxMag >= 5.0) { threatLevel = 'High Threat'; stateClass = 'danger-state'; }
                else if (maxMag >= 4.0) { threatLevel = 'Elevated Risk'; stateClass = 'warning-state'; }
            }

            if (threatLevel === 'safe') threatLevel = 'Stable Conditions';

            const card = document.createElement('div');
            card.className = `pinned-card ${stateClass}`;

            let html = `
                <button class="unpin-btn" data-loc="${data.location}" title="Unpin"><i class="fa-solid fa-xmark"></i></button>
                <div class="pinned-card-header">
                    <div class="pinned-card-title">${data.location}</div>
                    <div class="pinned-card-temp">${data.weather.temp != null ? data.weather.temp + '°' : '--'}</div>
                </div>
                <div class="pinned-card-status">${data.weather.condition}</div>
                <div style="font-size:0.85rem; margin-top:5px; color: ${stateClass === 'danger-state' ? 'var(--danger)' : stateClass === 'warning-state' ? 'var(--warning)' : 'var(--safe)'}">
                    <i class="fa-solid ${stateClass === 'danger-state' ? 'fa-radiation' : stateClass === 'warning-state' ? 'fa-triangle-exclamation' : 'fa-shield-check'}"></i> ${threatLevel}
                </div>
            `;

            card.innerHTML = html;

            card.addEventListener('click', (e) => {
                // If clicked unpin, don't trigger card click
                if (e.target.closest('.unpin-btn')) return;

                input.value = data.location;
                // scroll to top and submit form programmatic
                window.scrollTo({ top: 0, behavior: 'smooth' });
                form.dispatchEvent(new Event('submit'));
            });

            const unpinBtn = card.querySelector('.unpin-btn');
            unpinBtn.addEventListener('click', () => {
                const loc = unpinBtn.getAttribute('data-loc');
                pinnedCities = pinnedCities.filter(c => c.location !== loc);
                savePinnedCities();
                renderPinnedCities();

                if (currentCityData && currentCityData.location === loc) {
                    updatePinButtonState();
                }
            });

            pinnedGrid.appendChild(card);
        });
    }

    function startAutoRefresh(minutes) {
        // Clear existing if any
        if (refreshInterval) clearInterval(refreshInterval);

        const ms = minutes * 60 * 1000;

        const updateTimer = () => {
            const now = Date.now();
            if (nextRefreshTimestamp <= now) {
                refreshPinnedCities();
                nextRefreshTimestamp = now + ms;
            }

            const diff = Math.max(0, nextRefreshTimestamp - Date.now());
            const mins = Math.floor(diff / 60000);
            const secs = Math.floor((diff % 60000) / 1000);
            nextRefreshTime.innerHTML = `<i class="fa-solid fa-clock-rotate-left"></i> Updating in ${mins}:${secs.toString().padStart(2, '0')}`;
        };

        nextRefreshTimestamp = Date.now() + ms;
        setInterval(updateTimer, 1000);
        updateTimer();
    }

    async function refreshPinnedCities() {
        if (pinnedCities.length === 0) return;

        nextRefreshTime.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Refreshing data...`;

        for (let i = 0; i < pinnedCities.length; i++) {
            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ location: pinnedCities[i].location })
                });

                if (response.ok) {
                    const data = await response.json();
                    pinnedCities[i].data = data;

                    // Alert if high severity
                    if (data.anomaly && data.severity === 'High') {
                        // Use browser notification if available
                        if (Notification.permission === 'granted') {
                            new Notification(`CRITICAL ALERT: ${data.location}`, {
                                body: 'High severity anomaly detected in pinned location!',
                                icon: '/favicon.ico' // fallback
                            });
                        }
                    }
                }
            } catch (err) {
                console.error('Error auto-refreshing pinned city:', err);
            }
        }

        // Request notification permission if not asked
        if (Notification.permission !== 'granted' && Notification.permission !== 'denied') {
            Notification.requestPermission();
        }

        savePinnedCities();
        renderPinnedCities();

        // Update dashboard if currently viewing one of the refreshed cities
        if (currentCityData) {
            const upToDate = pinnedCities.find(c => c.location === currentCityData.location);
            if (upToDate) updateDashboard(upToDate.data);
        }
    }
});
