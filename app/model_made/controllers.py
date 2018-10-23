import json

from flask import Blueprint, request, Response
from sqlalchemy import desc
from sqlalchemy.orm.exc import NoResultFound

from app.model_made.models import ModelMadeVersion, ModelMade

mod = Blueprint('model_made', __name__, url_prefix='/api/v2/model-made')


@mod.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    try:
        version_result_current = ModelMadeVersion.query.order_by(desc(ModelMadeVersion.id)).first()
        if int(version) == int(version_result_current.version):
            result = {'status': 'failed', 'code': 200, 'messages': 'Version already satisfied'}
        else:
            try:
                res_model_made = []
                results_model_made = ModelMade.query.all()
                for result_model_made in results_model_made:
                    res_model_made.append({
                        'id': result_model_made.id,
                        'model': result_model_made.model,
                        'madein': result_model_made.madein
                    })
                result = {
                    'status': 'success',
                    'code': 200,
                    'messages': '',
                    'results': res_model_made,
                    'version': version_result_current.version
                }
            except:
                result = {'status': 'failed', 'code': 200, 'messages': ''}
    except NoResultFound:
        result = {'status': 'failed', 'code': 200, 'messages': 'Version not found'}
    return Response(response=json.dumps(result), mimetype="application/json")
