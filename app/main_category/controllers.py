import json

from flask import Blueprint, Response

from app.main_category.models import MainCategory

mod = Blueprint('main_category', __name__, url_prefix='/api/v2/main-category')


@mod.route('/', methods=['GET', 'POST'])
def index():

    res = []
    try:
        results = MainCategory.query.all()
        for result in results:
            res.append({
                'id': result.id,
                'name': result.name,
                'image': result.image
            })
        result = {'status': 'success', 'code': 200, 'messages':'', 'results': res}
    except():
        result = {'status': 'failed', 'code': 400, 'messages': ''}

    return Response(response=json.dumps(result), mimetype="application/json")
