import json

from flask import Blueprint, request, Response, render_template
from sqlalchemy import desc
from sqlalchemy.orm.exc import NoResultFound

from app.banner.models import Banner, BannerVersion

mod = Blueprint('banner', __name__, url_prefix='/api/v2/banner')
mod_view = Blueprint('banner_view', __name__, url_prefix='/banner')


@mod.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    try:
        version_result_current = BannerVersion.query.order_by(desc(BannerVersion.id)).first()
        if int(version) == int(version_result_current.version):
            result = {'status': 'failed', 'code': 200, 'messages': 'Version already satisfied'}
        else:
            try:
                res_banner = []
                results_banner = Banner.query.all()
                for result_banner in results_banner:
                    res_banner.append({
                        'id': result_banner.id,
                        'name': result_banner.name,
                        'src': result_banner.src
                    })
                result = {
                    'status': 'success',
                    'code': 200,
                    'messages': '',
                    'results': res_banner,
                    'version': version_result_current.version
                }
            except:
                result = {'status': 'failed', 'code': 200, 'messages': ''}
    except NoResultFound:
        result = {'status': 'failed', 'code': 200, 'messages': 'Version not found'}
    return Response(response=json.dumps(result), mimetype="application/json")


@mod_view.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        results = Banner.query.order_by(Banner.id).all()
        return render_template('banner/index.html', results=results)
