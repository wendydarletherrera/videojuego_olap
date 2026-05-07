from flask import Flask, render_template, request, jsonify
from config import Session
from models import (
    get_filtros_disponibles,
    get_kpis,
    get_olap_data,
    get_detalle_data,
)

app = Flask(__name__)


# ─────────────────────────────────────────────
#  Ruta principal — carga filtros y KPIs
# ─────────────────────────────────────────────
@app.route('/')
def index():
    years, platforms, genres, publishers = get_filtros_disponibles()
    kpis = get_kpis()
    return render_template(
        'index.html',
        years=years,
        platforms=platforms,
        genres=genres,
        publishers=publishers,
        kpis=kpis,
    )


# ─────────────────────────────────────────────
#  API — Datos OLAP para gráficos
# ─────────────────────────────────────────────
@app.route('/api/olap')
def api_olap():
    year      = request.args.get('year')
    platform  = request.args.get('platform')
    genre     = request.args.get('genre')
    publisher = request.args.get('publisher')

    rows = get_olap_data(year, platform, genre, publisher)

    # ── Ventas por año ──────────────────────────
    por_anio = {}
    for r in rows:
        k = str(r.year) if r.year else 'N/A'
        por_anio[k] = por_anio.get(k, 0) + (r.total_ventas or 0)

    # ── Ventas por género ───────────────────────
    por_genero = {}
    for r in rows:
        k = r.genre or 'N/A'
        por_genero[k] = por_genero.get(k, 0) + (r.total_ventas or 0)

    # ── Ventas por plataforma ───────────────────
    por_plataforma = {}
    for r in rows:
        k = r.platform or 'N/A'
        por_plataforma[k] = por_plataforma.get(k, 0) + (r.total_ventas or 0)

    # ── Ventas por región ───────────────────────
    regiones = {'NA': 0, 'EU': 0, 'JP': 0, 'Otros': 0}
    for r in rows:
        regiones['NA']    += r.ventas_na    or 0
        regiones['EU']    += r.ventas_eu    or 0
        regiones['JP']    += r.ventas_jp    or 0
        regiones['Otros'] += r.ventas_otros or 0

    # ── Top 10 publishers ───────────────────────
    por_publisher = {}
    for r in rows:
        k = r.publisher or 'N/A'
        por_publisher[k] = por_publisher.get(k, 0) + (r.total_ventas or 0)
    top10_pub = dict(sorted(por_publisher.items(), key=lambda x: x[1], reverse=True)[:10])

    return jsonify({
        'por_anio':       {'labels': list(por_anio.keys()),       'data': [round(v, 2) for v in por_anio.values()]},
        'por_genero':     {'labels': list(por_genero.keys()),     'data': [round(v, 2) for v in por_genero.values()]},
        'por_plataforma': {'labels': list(por_plataforma.keys()), 'data': [round(v, 2) for v in por_plataforma.values()]},
        'regiones':       {'labels': list(regiones.keys()),       'data': [round(v, 2) for v in regiones.values()]},
        'top_publishers': {'labels': list(top10_pub.keys()),      'data': [round(v, 2) for v in top10_pub.values()]},
    })


# ─────────────────────────────────────────────
#  API — Detalle para DataTables
# ─────────────────────────────────────────────
@app.route('/api/detalle')
def api_detalle():
    year      = request.args.get('year')
    platform  = request.args.get('platform')
    genre     = request.args.get('genre')
    publisher = request.args.get('publisher')

    rows = get_detalle_data(year, platform, genre, publisher)

    data = []
    for r in rows:
        data.append({
            'name':        r.name,
            'platform':    r.platform,
            'year':        r.year,
            'genre':       r.genre,
            'publisher':   r.publisher,
            'na_sales':    round(r.na_sales    or 0, 2),
            'eu_sales':    round(r.eu_sales    or 0, 2),
            'jp_sales':    round(r.jp_sales    or 0, 2),
            'other_sales': round(r.other_sales or 0, 2),
            'global_sales':round(r.global_sales or 0, 2),
        })

    return jsonify(data)


if __name__ == '__main__':
    app.run(debug=True)