import json

from flask import Blueprint, request, Response
from sqlalchemy import desc
from sqlalchemy.orm.exc import NoResultFound

from app import db
from app.service_center.models import ServiceCenterVersion, City, ServiceCenter, ServiceCenterPhone, ServiceCenterFax

mod = Blueprint('service-center', __name__, url_prefix='/api/v2/service-center')


@mod.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    try:
        version_result_current = ServiceCenterVersion.query.order_by(desc(ServiceCenterVersion.id)).first()
        if int(version) == int(version_result_current.version):
            result = {'status': 'failed', 'code': 200, 'messages': 'Version already satisfied'}
        else:
            try:
                res_city = []
                results_city = db.session.query(City.id, City.name, ServiceCenter.city).filter(City.id == ServiceCenter.city)\
                    .group_by(City.id, ServiceCenter.city).all()
                for result_city in results_city:
                    res_service_center = []
                    results_service_center = ServiceCenter.query.filter_by(city=result_city.id).all()
                    for result_service_center in results_service_center:
                        res_sc_phone = []
                        results_sc_phone = ServiceCenterPhone.query.filter_by(servicecenter=result_service_center.id)
                        for result_sc_phone in results_sc_phone:
                            res_sc_phone.append({
                                'number': result_sc_phone.phone
                            })
                        res_sc_fax = []
                        results_sc_fax = ServiceCenterFax.query.filter_by(servicecenter=result_service_center.id)
                        for result_sc_fax in results_sc_fax:
                            res_sc_fax.append({
                                'number': result_sc_fax.fax
                            })
                        res_service_center.append({
                            'id': result_service_center.id,
                            'name': result_service_center.name,
                            'address': result_service_center.address,
                            'phone': res_sc_phone,
                            'fax': res_sc_fax
                        })

                    res_city.append({
                        'id': result_city.id,
                        'name': result_city.name,
                        'service_center': res_service_center
                    })
                result = {
                    'status': 'success',
                    'code': 200, 'messages': '',
                    'results': res_city,
                    'version': version_result_current.version
                }
            except():
                result = {'status': 'failed', 'code': 200, 'messages': ''}
    except NoResultFound:
        result = {'status': 'failed', 'code': 200, 'messages': 'Version not found'}

    return Response(response=json.dumps(result), mimetype="application/json")
