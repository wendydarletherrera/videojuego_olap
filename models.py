from sqlalchemy import Column, Integer, String, Float, func
from sqlalchemy.orm import column_property
from config import Base, Session


# ─────────────────────────────────────────────
#  ORM — Vista OLAP principal (agrupada)
# ─────────────────────────────────────────────
class VwOlapVideojuegosCompleta(Base):
    __tablename__ = 'vw_olap_videojuegos_completa'

    id            = Column(Integer, primary_key=True)
    year          = Column(Integer)
    platform      = Column(String)
    genre         = Column(String)
    publisher     = Column(String)

    total_juegos     = Column(Integer)
    total_ventas     = Column(Float)
    ventas_na        = Column(Float)
    ventas_eu        = Column(Float)
    ventas_jp        = Column(Float)
    ventas_otros     = Column(Float)

    promedio_ventas  = Column(Float)
    max_venta        = Column(Float)
    min_venta        = Column(Float)

    pct_na           = Column(Float)
    pct_eu           = Column(Float)
    pct_jp           = Column(Float)

    ranking_global   = Column(Integer)


# ─────────────────────────────────────────────
#  ORM — Vista detalle (para DataTables)
# ─────────────────────────────────────────────
class VwDetalleVideojuegos(Base):
    __tablename__ = 'vw_detalle_videojuegos'

    # Usamos name+platform+year como PK compuesta simulada
    name         = Column(String, primary_key=True)
    platform     = Column(String, primary_key=True)
    year         = Column(Integer, primary_key=True)
    genre        = Column(String)
    publisher    = Column(String)
    na_sales     = Column(Float)
    eu_sales     = Column(Float)
    jp_sales     = Column(Float)
    other_sales  = Column(Float)
    global_sales = Column(Float)


# ─────────────────────────────────────────────
#  ORM — Vista KPIs generales
# ─────────────────────────────────────────────
class VwKpisGenerales(Base):
    __tablename__ = 'vw_kpis_generales'

    # Fila única — usamos un truco con primary_key ficticio
    total_juegos          = Column(Integer, primary_key=True)
    total_ventas_globales = Column(Float)
    anio_mayor_venta      = Column(Integer)
    genero_mas_vendido    = Column(String)
    plataforma_mas_vendida = Column(String)
    publisher_top         = Column(String)


# ─────────────────────────────────────────────
#  Helpers de consulta
# ─────────────────────────────────────────────

def get_filtros_disponibles():
    """Devuelve listas únicas de year, platform, genre, publisher."""
    session = Session()
    try:
        years      = [r[0] for r in session.query(VwOlapVideojuegosCompleta.year).distinct().order_by(VwOlapVideojuegosCompleta.year).all() if r[0]]
        platforms  = [r[0] for r in session.query(VwOlapVideojuegosCompleta.platform).distinct().order_by(VwOlapVideojuegosCompleta.platform).all() if r[0]]
        genres     = [r[0] for r in session.query(VwOlapVideojuegosCompleta.genre).distinct().order_by(VwOlapVideojuegosCompleta.genre).all() if r[0]]
        publishers = [r[0] for r in session.query(VwOlapVideojuegosCompleta.publisher).distinct().order_by(VwOlapVideojuegosCompleta.publisher).all() if r[0]]
        return years, platforms, genres, publishers
    finally:
        session.close()


def get_kpis():
    """Devuelve el registro único de KPIs."""
    session = Session()
    try:
        return session.query(VwKpisGenerales).first()
    finally:
        session.close()


def get_olap_data(year=None, platform=None, genre=None, publisher=None):
    """Consulta la vista OLAP con filtros opcionales."""
    session = Session()
    try:
        q = session.query(VwOlapVideojuegosCompleta)
        if year:
            q = q.filter(VwOlapVideojuegosCompleta.year == int(year))
        if platform:
            q = q.filter(VwOlapVideojuegosCompleta.platform == platform)
        if genre:
            q = q.filter(VwOlapVideojuegosCompleta.genre == genre)
        if publisher:
            q = q.filter(VwOlapVideojuegosCompleta.publisher == publisher)
        return q.order_by(VwOlapVideojuegosCompleta.total_ventas.desc()).all()
    finally:
        session.close()


def get_detalle_data(year=None, platform=None, genre=None, publisher=None):
    """Consulta la vista detalle con filtros opcionales."""
    session = Session()
    try:
        q = session.query(VwDetalleVideojuegos)
        if year:
            q = q.filter(VwDetalleVideojuegos.year == int(year))
        if platform:
            q = q.filter(VwDetalleVideojuegos.platform == platform)
        if genre:
            q = q.filter(VwDetalleVideojuegos.genre == genre)
        if publisher:
            q = q.filter(VwDetalleVideojuegos.publisher == publisher)
        return q.order_by(VwDetalleVideojuegos.global_sales.desc()).limit(500).all()
    finally:
        session.close()