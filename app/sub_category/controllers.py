import json

from flask import Blueprint, Response

from app.sub_category.models import SubCategory

mod = Blueprint('sub_category', __name__, url_prefix='/api/v2/sub-category')


@mod.route('/', methods=['GET', 'POST'])
def index():
    results = SubCategory.query.all()
    res = []
    for result in results:
        res.append({
            'id': result.id,
            'name': result.name,
            'maincategory': result.maincategory,
            'type': result.type
        })

    return Response(response=json.dumps(res), mimetype="application/json")
