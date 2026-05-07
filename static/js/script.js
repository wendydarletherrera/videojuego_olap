/* ══════════════════════════════════════════════
   GAMESTATS — script.js
   Charts: Chart.js  |  Table: DataTables
══════════════════════════════════════════════ */

'use strict';

// ── Color palettes ───────────────────────────
const PALETTE = [
    '#a855f7', '#c084fc', '#e879f9', '#7c3aed',
    '#06d6a0', '#ffd166', '#38bdf8', '#f472b6',
    '#fb923c', '#4ade80'
];

const CHART_DEFAULTS = {
    color: '#8891a4',
    borderColor: '#252830',
    backgroundColor: 'transparent',
};

// Apply global Chart.js defaults for dark theme
Chart.defaults.color          = '#8891a4';
Chart.defaults.borderColor    = '#252830';
Chart.defaults.font.family    = "'DM Sans', sans-serif";
Chart.defaults.font.size      = 12;

// ── State ────────────────────────────────────
let charts = {};
let tabla  = null;

// ── Helpers ──────────────────────────────────
function getFilters() {
    return {
        year:      document.getElementById('f-year').value,
        platform:  document.getElementById('f-platform').value,
        genre:     document.getElementById('f-genre').value,
        publisher: document.getElementById('f-publisher').value,
    };
}

function buildQueryString(params) {
    return Object.entries(params)
        .filter(([, v]) => v)
        .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
        .join('&');
}

function showLoading(show) {
    document.querySelector('.loading-overlay').classList.toggle('active', show);
}

function destroyChart(id) {
    if (charts[id]) {
        charts[id].destroy();
        delete charts[id];
    }
}

// ── Chart factory ────────────────────────────
function makeBarChart(id, labels, data, label, color) {
    destroyChart(id);
    const ctx = document.getElementById(id).getContext('2d');
    charts[id] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label,
                data,
                backgroundColor: color + 'cc',
                borderColor: color,
                borderWidth: 1,
                borderRadius: 4,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252830' }, ticks: { maxRotation: 45 } },
                y: { grid: { color: '#252830' } }
            }
        }
    });
}

function makeHBarChart(id, labels, data, label) {
    destroyChart(id);
    const ctx = document.getElementById(id).getContext('2d');
    charts[id] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label,
                data,
                backgroundColor: PALETTE.map(c => c + 'bb'),
                borderColor: PALETTE,
                borderWidth: 1,
                borderRadius: 3,
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252830' } },
                y: { grid: { color: '#1c2028' } }
            }
        }
    });
}

function makeDonutChart(id, labels, data, label) {
    destroyChart(id);
    const ctx = document.getElementById(id).getContext('2d');
    charts[id] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                label,
                data,
                backgroundColor: PALETTE.map(c => c + 'cc'),
                borderColor: '#161920',
                borderWidth: 2,
                hoverOffset: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            cutout: '62%',
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        boxWidth: 12,
                        padding: 14,
                        font: { size: 11 }
                    }
                }
            }
        }
    });
}

function makeRadarChart(id, labels, data, label) {
    destroyChart(id);
    const ctx = document.getElementById(id).getContext('2d');
    charts[id] = new Chart(ctx, {
        type: 'radar',
        data: {
            labels,
            datasets: [{
                label,
                data,
                backgroundColor: 'rgba(168,85,247,0.15)',
                borderColor: '#a855f7',
                borderWidth: 2,
                pointBackgroundColor: '#a855f7',
                pointRadius: 4,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                r: {
                    grid: { color: '#252830' },
                    pointLabels: { font: { size: 12 }, color: '#8891a4' },
                    ticks: { display: false }
                }
            },
            plugins: { legend: { display: false } }
        }
    });
}

function makeLineChart(id, labels, data, label, color) {
    destroyChart(id);
    const ctx = document.getElementById(id).getContext('2d');

    // Gradient fill
    const gradient = ctx.createLinearGradient(0, 0, 0, 220);
    gradient.addColorStop(0, color + '55');
    gradient.addColorStop(1, color + '05');

    charts[id] = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label,
                data,
                borderColor: color,
                borderWidth: 2,
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                pointRadius: 3,
                pointBackgroundColor: color,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: '#252830' } },
                y: { grid: { color: '#252830' } }
            }
        }
    });
}

// ── Render Charts ────────────────────────────
function renderCharts(d) {
    makeLineChart('chart-anio',        d.por_anio.labels,       d.por_anio.data,       'Ventas (M)',         '#a855f7');
    makeDonutChart('chart-genero',     d.por_genero.labels,     d.por_genero.data,     'Ventas por Género');
    makeRadarChart('chart-region',     d.regiones.labels,       d.regiones.data,       'Ventas por Región');
    makeHBarChart('chart-publishers',  d.top_publishers.labels, d.top_publishers.data, 'Top Publishers');
    makeBarChart('chart-plataforma',   d.por_plataforma.labels, d.por_plataforma.data, 'Ventas (M)',         '#7c3aed');
}

// ── Render Table ─────────────────────────────
function renderTabla(rows) {
    if (tabla) {
        tabla.destroy();
        tabla = null;
    }

    const tbody = document.getElementById('tabla-body');
    tbody.innerHTML = '';

    rows.forEach(r => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${r.name}</td>
            <td>${r.platform}</td>
            <td>${r.year ?? '—'}</td>
            <td>${r.genre}</td>
            <td>${r.publisher}</td>
            <td>${r.na_sales.toFixed(2)}</td>
            <td>${r.eu_sales.toFixed(2)}</td>
            <td>${r.jp_sales.toFixed(2)}</td>
            <td>${r.other_sales.toFixed(2)}</td>
            <td><span>${r.global_sales.toFixed(2)}</span></td>
        `;
        tbody.appendChild(tr);
    });

    tabla = new DataTable('#tabla-detalle', {
        pageLength: 10,
        lengthMenu: [10, 25, 50, 100],
        order: [[9, 'desc']],
        language: {
            search:      'Buscar:',
            lengthMenu:  'Mostrar _MENU_ registros',
            info:        'Mostrando _START_ a _END_ de _TOTAL_ registros',
            infoEmpty:   'Sin registros disponibles',
            zeroRecords: 'No se encontraron coincidencias',
            paginate: {
                first:    'Primero',
                last:     'Último',
                next:     'Siguiente',
                previous: 'Anterior'
            }
        }
    });
}

// ── Main fetch ───────────────────────────────
async function cargarDatos() {
    showLoading(true);
    const qs = buildQueryString(getFilters());

    try {
        const [resOlap, resDetalle] = await Promise.all([
            fetch(`/api/olap?${qs}`),
            fetch(`/api/detalle?${qs}`)
        ]);

        const [olapData, detalleData] = await Promise.all([
            resOlap.json(),
            resDetalle.json()
        ]);

        renderCharts(olapData);
        renderTabla(detalleData);
    } catch (err) {
        console.error('Error cargando datos:', err);
    } finally {
        showLoading(false);
    }
}

// ── Events ───────────────────────────────────
document.getElementById('btn-filtrar').addEventListener('click', cargarDatos);

document.getElementById('btn-reset').addEventListener('click', () => {
    ['f-year', 'f-platform', 'f-genre', 'f-publisher'].forEach(id => {
        document.getElementById(id).value = '';
    });
    cargarDatos();
});

// Sidebar active link on scroll
const sections = document.querySelectorAll('section[id]');
const navLinks  = document.querySelectorAll('.nav-item');

window.addEventListener('scroll', () => {
    let current = '';
    sections.forEach(s => {
        if (window.scrollY >= s.offsetTop - 80) current = s.id;
    });
    navLinks.forEach(a => {
        a.classList.toggle('active', a.getAttribute('href') === '#' + current);
    });
}, { passive: true });

// ── Init ─────────────────────────────────────
window.addEventListener('load', cargarDatos);