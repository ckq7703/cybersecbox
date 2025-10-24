from flask import Blueprint

scanner_bp = Blueprint(
    'scanner',
    __name__,
    url_prefix='/scanner'
)

from . import routes
