import json

from flask import Blueprint, Response

from app.main_category.models import MainCategory

mod = Blueprint('main_category', __name__, url_prefix='/api/v2/main-category')


@mod.route('/', methods=['GET', 'POST'])
def index():
    results = MainCategory.query.all()
    res = []
    for result in results:
        res.append({
            'id': result.id,
            'name': result.name
        })

    return Response(response=json.dumps(res), mimetype="application/json")
