import json

from flask import Blueprint, request, Response
from sqlalchemy import desc
from sqlalchemy.orm.exc import NoResultFound

from app import db
from app.service_center.models import City
from app.dealer.models import Dealer, DealerVersion, DealerPhone, DealerFax

mod = Blueprint('dealer', __name__, url_prefix='/api/v2/dealer')


@mod.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    try:
        version_result_current = DealerVersion.query.order_by(desc(DealerVersion.id)).first()
        if int(version) == int(version_result_current.version):
            result = {'status': 'failed', 'code': 200, 'messages': 'Version already satisfied'}
        else:
            try:
                res_city = []
                results_city = db.session.query(City.id, City.name, Dealer.city).filter(City.id == Dealer.city)\
                    .group_by(City.id, Dealer.city).all()
                for result_city in results_city:
                    res_dealer = []
                    results_delaer = Dealer.query.filter_by(city=result_city.id).all()
                    for result_dealer in results_delaer:
                        res_dealer_phone = []
                        results_dealer_phone = DealerPhone.query.filter_by(dealer=result_dealer.id).all()
                        for result_dealer_phone in results_dealer_phone:
                            res_dealer_phone.append({
                                'number': result_dealer_phone.phone
                            })
                        res_dealer_fax = []
                        results_dealer_fax = DealerFax.query.filter_by(dealer=result_dealer.id).all()
                        for result_dealer_fax in results_dealer_fax:
                            res_dealer_fax.append({
                                'number': result_dealer_fax.fax
                            })
                        res_dealer.append({
                            'id': result_dealer.id,
                            'name': result_dealer.name,
                            'address': result_dealer.address,
                            'phone': res_dealer_phone,
                            'fax': res_dealer_fax
                        })
                    res_city.append({
                        'id': result_city.id,
                        'name': result_city.name,
                        'dealers': res_dealer
                    })
                result = {
                    'status': 'success',
                    'code': 200, 'messages': '',
                    'results': res_city,
                    'version': version_result_current.version
                }
            except:
                result = {'status': 'failed', 'code': 200, 'messages': ''}
    except NoResultFound:
        result = {'status': 'failed', 'code': 200, 'messages': 'Version not found'}

    return Response(response=json.dumps(result), mimetype="application/json")
