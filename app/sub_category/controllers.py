import json

from flask import Blueprint, Response, request

from app.sub_category.models import SubCategory

mod = Blueprint('sub_category', __name__, url_prefix='/api/v2/sub-category')


@mod.route('/', methods=['GET', 'POST'])
def index():
    maincategory = request.args.get('maincategory')
    type = request.args.get('type')
    if maincategory:
        results = SubCategory.query.filter_by(maincategory=maincategory).all()
    elif type:
        results = SubCategory.query.filter_by(type=type)
    else:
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
