import json

from flask import Blueprint, request, Response, render_template, redirect, url_for, g, session, make_response
from sqlalchemy import desc, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import NoResultFound

from app import db, app, not_safe
from app.common import constants
from app.accounts.models import User
from app.common.decorators import requires_login
from app.dealer.models import Dealer, DealerPhone, DealerFax, DealerVersion
from app.service_center.models import ServiceCenterVersion, City, ServiceCenter, ServiceCenterPhone, ServiceCenterFax

mod = Blueprint('service_center', __name__, url_prefix='/api/v2/service-center')
mod_view = Blueprint('service_center_view', __name__, url_prefix='/dealer-service-center')


@mod.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    if version in not_safe:
        app.logger.info('not safe')
        result = {'status': 'failed', 'code': 400, 'messages': 'version is not safe'}
        return Response(response=json.dumps(result), mimetype="application/json")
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


@mod_view.before_request
def before_request():
    """
    pull user's profile from the database before every request are treated
    """
    g.user = None
    if 'user_id' in session:
        g.user = User.query.get(session['user_id'])


@mod_view.route('/', methods=['GET', 'POST'])
@requires_login
def index():
    user = g.user
    super_user = user.level_user_id == 1

    if not super_user:
        return redirect(url_for('index'))

    if request.method == 'GET':
        delete_city = request.args.get('delete-city')
        delete_dealer = request.args.get('delete-dealer')
        delete_service_center = request.args.get('delete-service-center')
        delete_sc_phone = request.args.get('delete-scp')
        delete_sc_fax = request.args.get('delete-scf')
        delete_dealer_phone = request.args.get('delete-dp')
        delete_dealer_fax = request.args.get('delete-df')

        if delete_city:
            if delete_city in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')
                City.query.filter_by(id=id).delete()
                db.session.commit()
                return redirect(url_for('service_center_view.index', super_user=super_user))
            except IntegrityError:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='This data have related data linked'))
        elif delete_dealer:
            if delete_dealer in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')

                count_dealer_phone = db.session.query(func.count(DealerPhone.id)).filter_by(dealer=id).scalar()
                if count_dealer_phone > 0:
                    DealerPhone.query.filter_by(dealer=id).delete()
                    db.session.commit()

                count_dealer_fax = db.session.query(func.count(DealerFax.id)).filter_by(dealer=id).scalar()
                if count_dealer_fax > 0:
                    DealerFax.query.filter_by(dealer=id).delete()
                    db.session.commit()

                Dealer.query.filter_by(id=id).delete()
                db.session.commit()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('service_center_view.index', super_user=super_user))
            except IntegrityError:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_service_center:
            if delete_service_center in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')
                if id in not_safe:
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                count_service_center_phone = db.session.query(func.count(ServiceCenterPhone.id)).filter_by(servicecenter=id).scalar()
                if count_service_center_phone > 0:
                    ServiceCenterPhone.query.filter_by(servicecenter=id).delete()
                    db.session.commit()

                count_service_center_fax = db.session.query(func.count(ServiceCenterFax.id)).filter_by(servicecenter=id).scalar()
                if count_service_center_fax > 0:
                    ServiceCenterFax.query.filter_by(servicecenter=id).delete()
                    db.session.commit()

                ServiceCenter.query.filter_by(id=id).delete()
                db.session.commit()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('service_center_view.index', super_user=super_user))
            except IntegrityError:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_sc_phone:
            if delete_sc_phone in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')
                if id in not_safe:
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response
                ServiceCenterPhone.query.filter_by(id=id).delete()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('service_center_view.index', super_user=super_user))
            except:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_sc_fax:
            if delete_sc_fax in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')
                if id in not_safe:
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response
                ServiceCenterFax.query.filter_by(id=id).delete()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('service_center_view.index'))
            except:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_dealer_phone:
            if delete_dealer_phone in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')
                if id in not_safe:
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response
                DealerPhone.query.filter_by(id=id).delete()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('service_center_view.index'))
            except:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_dealer_fax:
            if delete_dealer_fax in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.args.get('id')
                if id in not_safe:
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response
                DealerFax.query.filter_by(id=id).delete()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('service_center_view.index', super_user=super_user))
            except:
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Delete Failed'))
        else:
            cities = City.query.order_by(City.id).all()
            service_centers = db.session.query(ServiceCenter, City)\
                .join(City, ServiceCenter.city == City.id)\
                .order_by(ServiceCenter.id)\
                .all()
            res_sc = []
            for service_center in service_centers:
                rs_scp = ServiceCenterPhone.query.filter_by(servicecenter=service_center.ServiceCenter.id).all()
                rs_scf = ServiceCenterFax.query.filter_by(servicecenter=service_center.ServiceCenter.id).all()
                res_sc.append({
                    'id': service_center.ServiceCenter.id,
                    'name': service_center.ServiceCenter.name,
                    'address': service_center.ServiceCenter.address,
                    'phone': rs_scp,
                    'fax': rs_scf,
                    'city': service_center.City.name
                })
            dealers = db.session.query(Dealer, City)\
                .join(City, Dealer.city == City.id)\
                .order_by(Dealer.id)\
                .all()
            res_d = []
            for dealer in dealers:
                rs_dp = DealerPhone.query.filter_by(dealer=dealer.Dealer.id).all()
                rs_df = DealerFax.query.filter_by(dealer=dealer.Dealer.id).all()
                res_d.append({
                    'id': dealer.Dealer.id,
                    'name': dealer.Dealer.name,
                    'address': dealer.Dealer.address,
                    'phone': rs_dp,
                    'fax': rs_df,
                    'city': dealer.City.name
                })
            return render_template('service_center/index.html', cities=cities, service_centers=res_sc, dealers=res_d, super_user=super_user)
    elif request.method == 'POST':
        city = request.args.get('city')
        dealer = request.args.get('dealer')
        service_center = request.args.get('service-center')
        phone_dealer = request.args.get('phone-dealer')
        phone_service_center = request.args.get('phone-service-center')
        edit_city = request.args.get('edit-city')
        edit_service_center = request.args.get('edit-service-center')
        edit_dealer = request.args.get('edit-dealer')

        if city:
            if city in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                result = City(
                    name=request.form['name']
                )
                db.session.add(result)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))

            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif dealer:
            if dealer in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                name = request.form['name']
                address = request.form['address']
                city = request.form['city']

                if (name in not_safe) or (address in not_safe) or (city in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                result = Dealer(
                    name=name,
                    address=address,
                    city=city,
                    phone=" "
                )
                db.session.add(result)
                db.session.commit()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))
            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif service_center:
            if service_center in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                name = request.form['name']
                address = request.form['address']
                city = request.form['city']

                if (name in not_safe) or (address in not_safe) or (city in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                result = ServiceCenter(
                    name=name,
                    address=address,
                    city=city,
                    phone=" "
                )
                db.session.add(result)
                db.session.commit()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))
            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif phone_dealer:
            if phone_dealer in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                type = request.form['type']
                number = request.form['number']
                id = request.form['id']

                if (type in not_safe) or (number in not_safe) or (id in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                if type == 'Phone':
                    result = DealerPhone(
                        phone=number,
                        dealer=id
                    )
                    db.session.add(result)
                    db.session.commit()
                elif type == 'Fax':
                    result = DealerFax(
                        fax=number,
                        dealer=id
                    )
                    db.session.add(result)
                    db.session.commit()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))
            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif phone_service_center:
            if phone_service_center in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                type = request.form['type']
                number = request.form['number']
                id = request.form['id']

                if (type in not_safe) or (number in not_safe) or (id in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                if type == 'Phone':
                    result = ServiceCenterPhone(
                        phone=number,
                        servicecenter=id
                    )
                    db.session.add(result)
                    db.session.commit()
                elif type == 'Fax':
                    result = ServiceCenterFax(
                        fax=number,
                        servicecenter=id
                    )
                    db.session.add(result)
                    db.session.commit()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))
            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif edit_city:
            if edit_city in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.form['id']
                name = request.form['name']

                if (name in not_safe) or (id in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                result = City.query.filter_by(id=id).first()
                result.name = name
                db.session.add(result)
                db.session.commit()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))

            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif edit_service_center:
            if edit_service_center in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.form['id']
                name = request.form['name']
                address = request.form['address']
                city = request.form['city']

                if (name in not_safe) or (id in not_safe) or (address in not_safe) or (city in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                result = ServiceCenter.query.filter_by(id=id).first()
                result.name = name
                result.address = address
                result.city = city
                db.session.add(result)
                db.session.commit()

                version = ServiceCenterVersion.query.order_by(ServiceCenterVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ServiceCenterVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))

            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
        elif edit_dealer:
            if edit_dealer in not_safe:
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response
            try:
                id = request.form['id']
                name = request.form['name']
                address = request.form['address']
                city = request.form['city']

                if (name in not_safe) or (id in not_safe) or (address in not_safe) or (city in not_safe):
                    app.logger.info('not safe')
                    response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                    response.headers['X-XSS-Protection'] = '1; mode=block'
                    return response

                result = Dealer.query.filter_by(id=id).first()
                result.name = name
                result.address = address
                result.city = city
                db.session.add(result)
                db.session.commit()

                version = DealerVersion.query.order_by(DealerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = DealerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('service_center_view.index', super_user=super_user))

            except():
                return redirect(url_for('service_center_view.index', super_user=super_user, message='Can not process'))
