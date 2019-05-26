import json

import jwt
from flask import Blueprint, render_template, request, jsonify,\
    redirect, url_for, session, g, Response, make_response
from sqlalchemy import and_, desc, cast, Date
from sqlalchemy.exc import IntegrityError

from app import app, db, csrf, not_safe
from app.accounts.models import User
from app.catalog.models import Model, SubCategory
from app.common import constants
from app.common.decorators import requires_login, nocache
from app.dealer.models import Dealer
from app.guaranty.models import Guaranty, Comment
from app.common.crypto import CipherPy
import string
import logging

from app.service_center.models import City

logger = logging.getLogger(__name__)


mod = Blueprint('guaranty', __name__, url_prefix='/warranty')
mod_v2 = Blueprint("warranty", __name__, url_prefix='/api/v2/warranty')


@mod.before_request
def before_request():
    """
    pull user's profile from the database before every request are treated
    """
    g.user = None
    if 'user_id' in session:
        g.user = User.query.get(session['user_id'])


@mod.route('/', methods=['PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/search', methods=['PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/add', methods=['GET', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/view', methods=['PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/view/<int:page>', methods=['POST', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/comment', methods=['GET', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/export_filter', methods=['POST', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/api/add_warranty', methods=['GET', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/api/v2/add_warranty', methods=['GET', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
def not_allowed(*args, **kwargs):
    return Response('', status=405)


@mod.route('/', methods=['GET', 'POST'])
@mod.route('/search', methods=['GET', 'POST'])
@requires_login
@nocache
def guaranty_search():
    if request.method == 'POST' and request.is_xhr:
        phone_number = request.form.get('phoneNumber', None)
        guaranty_number = request.form.get('guarantyNumber', None)
        serial_number = request.form.get('serialNumber', None)
        address = request.form.get('address', None)
        city = request.form.get('city', None)

        if (phone_number in not_safe) or (guaranty_number in not_safe) or (serial_number in not_safe)\
                or (address in not_safe) or (city in not_safe):
            app.logger.info('not safe')
            response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        if guaranty_number is not "":
            target = "No Kartu Garansi = {}".format(guaranty_number)
        elif serial_number is not "":
            target = "No.Seri = {}".format(serial_number)
        elif address is not "":
            target = "Alamat = {}".format(address)
        elif phone_number is not "":
            target = "No Telephone = {}".format(phone_number)
        elif city is not "":
            target = "Kota = {}".format(city)
        from app.common.util import PixUtil
        user = g.user
        PixUtil.generate_log(user.username, target, constants.DESCRIPTION_LOG_WARRANTY_SEARCH)

        guaranties = None
        filter_group = []
        if phone_number:
            filter_group.append(Guaranty.phone.contains(phone_number))

        if guaranty_number:
            filter_group.append(Guaranty.kd_number.contains(guaranty_number))

        if serial_number:
            filter_group.append(Guaranty.serial_number.contains(serial_number))

        if address:
            filter_group.append(Guaranty.address.contains(address.lower()))

        if city:
            filter_group.append(Guaranty.city.contains(city.lower()))

        if len(filter_group) > 1:
            guaranties = Guaranty.query.filter(and_(*filter_group)).all()
        elif len(filter_group) == 1:
            guaranties = Guaranty.query.filter(filter_group[0]).all()

        if guaranties:
            return jsonify(data=[c.serialize for c in guaranties])
        else:
            return "{}"

    user = g.user
    super_user = user.level_user_id == 1

    return render_template('guaranty/guaranty_search.html', super_user=super_user)


@mod.route('/add', methods=['POST'])
@requires_login
def add_comment():
    comment_str = request.form.get('comment', None)
    guarantyid = request.form.get('guarantyId', None)

    if (comment_str in not_safe) or (guarantyid in not_safe):
        app.logger.info('not safe')
        response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
        response.headers['X-XSS-Protection'] = '1; mode=block'
        return response

    if not guarantyid:
        return redirect(url_for('.guaranty_search', messages=constants.MESSAGE_SERVER_PROBLEM))
    elif not comment_str:
        return redirect(url_for('.guaranty_search', messages=constants.MESSAGE_COMMENT_MUST_BE_FILLED))
    else:
        try:
            guaranty = db.session.query(Guaranty).get(guarantyid)
            user = g.user
            comment = Comment(content=comment_str, guaranties=guaranty, user=user)
            db.session.add(comment)
            db.session.commit()
            from app.common.util import PixUtil
            PixUtil.generate_log(user.username, guaranty.kd_number, constants.DESCRIPTION_LOG_COMMENT)
            return redirect(url_for('guaranty.guaranty_search'))
        except Exception as e:
            logger.exception(e)
            db.session.rollback()

    return redirect(url_for('.guaranty_search'))


@mod.route('/view', methods=['GET', 'POST'], defaults={'page': 1})
@mod.route('/view/<int:page>', methods=['GET'])
@requires_login
@nocache
def guaranty_view(page):
    user = g.user
    super_user = user.level_user_id == 1

    if not super_user:
        return redirect(url_for('index'))

    if request.method == 'POST':
        try:
            dealer_id = request.form['dealer']
            model_id = request.form['model']
            rs_dealer = Dealer.query.filter_by(id=dealer_id).first()
            rs_model = Model.query.filter_by(id=model_id).first()
            rs_sub_category = SubCategory.query.filter_by(id=rs_model.subcategory).first()

            if (dealer_id in not_safe) or (model_id in not_safe):
                app.logger.info('not safe')
                response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
                response.headers['X-XSS-Protection'] = '1; mode=block'
                return response

            result = Guaranty(
                kd_number=request.form['kd_number'],
                name=request.form['name'],
                address=request.form['address'],
                phone=request.form['phone'],
                store_name=rs_dealer.name,
                store_address=rs_dealer.address,
                item_type=rs_sub_category.name,
                item_model=rs_model.name,
                serial_number=request.form['serial_number'],
                reg_number=request.form['reg_number'],
                buying_date=request.form['buying_date'],
                city=request.form['city']
            )
            db.session.add(result)
            db.session.commit()
            return redirect(url_for('guaranty.guaranty_view', super_user=super_user))
        except:
            return redirect(url_for('guaranty.guaranty_view', super_user=super_user, message='Can not process'))

    dealers = Dealer.query.order_by(Dealer.id).all()
    models = Model.query.order_by(Model.id).all()
    cities = City.query.order_by(City.id).all()

    str_from_date = request.args.get('fromDate', None)
    str_to_date = request.args.get('toDate', None)

    if (str_from_date in not_safe) or (str_to_date in not_safe):
        app.logger.info('not safe')
        response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
        response.headers['X-XSS-Protection'] = '1; mode=block'
        return response

    if str_from_date and str_to_date:
        try:
            import datetime
            from_date = datetime.datetime.strptime(str_from_date, '%d/%m/%Y').date()
            to_date = datetime.datetime.strptime(str_to_date, '%d/%m/%Y').date()
        except Exception as e:
            logger.exception(e)
            return redirect(url_for('.guaranty_view'))

        try:
            pagination = Guaranty.query.\
                filter(cast(Guaranty.created_at, Date).between(from_date, to_date)).\
                order_by(desc(Guaranty.id)).paginate(page, constants.PAGING_PER_PAGE)
            guaranties = pagination.items
        except Exception as e:
            logger.exception(e)
            pagination = Guaranty.query.\
                filter(cast(Guaranty.created_at, Date).between(from_date, to_date)).\
                order_by(desc(Guaranty.id)).paginate(1, constants.PAGING_PER_PAGE)
            guaranties = pagination.items
    else:
        try:
            pagination = Guaranty.query.order_by(desc(Guaranty.id)).paginate(page, constants.PAGING_PER_PAGE)
            guaranties = pagination.items
        except Exception as e:
            logger.exception(e)
            pagination = Guaranty.query.order_by(desc(Guaranty.id)).paginate(1, constants.PAGING_PER_PAGE)
            guaranties = pagination.items

    return render_template('guaranty/guaranty_view.html', guaranties=guaranties, pagination=pagination,
                           super_user=super_user, dealers=dealers, models=models, cities=cities)


@mod.route('/comment', methods=['POST'])
@requires_login
def comment_search():
    if request.is_xhr:
        guarantyid = request.form.get('guarantyId', None)

        if guarantyid in not_safe:
            app.logger.info('not safe')
            response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        comments = None
        if guarantyid:
            comments = Comment.query.filter(Comment.guaranty_id == guarantyid).all()

        if comments:
            cipher = CipherPy()
            return jsonify(data=cipher.decrypt_internal([c.serialize for c in comments]))

    return "{}"


from flask.ext import excel
import pyexcel.ext.xls

@mod.route("/export_filter", methods=['GET'])
@requires_login
def export_filter():
    user = g.user
    super_user = user.level_user_id == 1

    if not super_user:
        return redirect(url_for('index'))

    str_from_date = request.args.get('fromDate', None)
    str_to_date = request.args.get('toDate', None)

    if str_from_date and str_to_date:
        try:
            import datetime
            from_date = datetime.datetime.strptime(str_from_date, '%d/%m/%Y').date()
            to_date = datetime.datetime.strptime(str_to_date, '%d/%m/%Y').date()

            query_sets = Guaranty.query.\
                filter(cast(Guaranty.created_at, Date).between(from_date, to_date)).\
                order_by(desc(Guaranty.id)).all()

            # column_names = ['kd_number', 'name', 'address', 'phone', 'buying_date', 'store_name', 'store_address',
            #                 'item_type', 'item_model', 'serial_number', 'reg_number']
            # return excel.make_response_from_query_sets(query_sets, column_names, "xls")

            data = [c.serialize_excel for c in query_sets]
            from app.common.util import PixUtil
            user = g.user
            PixUtil.generate_log(user.username, constants.DESCRIPTION_LOG_WARRANTY_EXPORT)

            exFile = excel.make_response_from_records(data, "xls", status=200)
            exFile.headers['Content-Disposition'] = 'attachment; filename=warranty.xls'
            return exFile
        except Exception as e:
            logger.exception(e)
            return redirect(url_for('.guaranty_view'))
    else:
        return redirect(url_for('.guaranty_view'))

@csrf.exempt
@mod.route('/api/add_warranty', methods=['POST'])
def api_add_guaranty():
    # kd_number = request.form.get('kd_number', None)
    # name = request.form.get('name', None)
    # address = request.form.get('address', None)
    # phone = request.form.get('phone', None)
    # city = request.form.get('city', None)
    # str_buying_date = request.form.get('buying_date', None)
    # store_name = request.form.get('store_name', None)
    # store_address = request.form.get('store_address', None)
    # item_type = request.form.get('item_type', None)
    # item_model = request.form.get('item_model', None)
    # serial_number = request.form.get('serial_number', None)
    # reg_number = request.form.get('reg_number', None)
    # secret = request.form.get('secret', None)
    #
    # from app.common.crypto import CipherPy
    # cipher = CipherPy()
    # secret_decrypt = filter(string.printable.__contains__, cipher.decrypt(secret))
    #
    # if secret_decrypt != constants.SECRET_KEY_API:
    #     return jsonify(message=constants.MESSAGE_YOU_NOT_AUTHORIZE)
    #
    # if not kd_number:
    #     return jsonify(message=constants.MESSAGE_KD_NUMBER_MUST_BE_FILLED)
    # if len(kd_number) > 100:
    #     return jsonify(message=constants.MESSAGE_KD_NUMBER_GREATER_THAN)
    # elif not name:
    #     return jsonify(message=constants.MESSAGE_NAME_MUST_BE_FILLED)
    # if len(name) > 100:
    #     return jsonify(message=constants.MESSAGE_NAME_GREATER_THAN)
    # elif not address:
    #     return jsonify(message=constants.MESSAGE_ADDRESS_MUST_BE_FILLED)
    # elif not phone:
    #     return jsonify(message=constants.MESSAGE_PHONE_MUST_BE_FILLED)
    # if len(phone) > 50:
    #     return jsonify(message=constants.MESSAGE_PHONE_GREATER_THAN)
    # elif not city:
    #     return jsonify(message=constants.MESSAGE_CITY_MUST_BE_FILLED)
    # if len(city) > 100:
    #     return jsonify(message=constants.MESSAGE_CITY_GREATER_THAN)
    # elif not str_buying_date:
    #     return jsonify(message=constants.MESSAGE_BUYING_DATE_MUST_BE_FILLED)
    # elif not store_name:
    #     return jsonify(message=constants.MESSAGE_STORE_NAME_MUST_BE_FILLED)
    # if len(store_name) > 100:
    #     return jsonify(message=constants.MESSAGE_STORE_NAME_GREATER_THAN)
    # elif not store_address:
    #     return jsonify(message=constants.MESSAGE_STORE_ADDRESS_MUST_BE_FILLED)
    # elif not item_type:
    #     return jsonify(message=constants.MESSAGE_ITEM_TYPE_MUST_BE_FILLED)
    # if len(item_type) > 100:
    #     return jsonify(message=constants.MESSAGE_ITEM_TYPE_GREATER_THAN)
    # elif not item_model:
    #     return jsonify(message=constants.MESSAGE_ITEM_MODEL_MUST_BE_FILLED)
    # if len(item_model) > 100:
    #     return jsonify(message=constants.MESSAGE_ITEM_MODEL_GREATER_THAN)
    # else:
    #     if serial_number and len(serial_number) > 100:
    #         return jsonify(message=constants.MESSAGE_SERIAL_NUMBER_GREATER_THAN)
    #
    #     if reg_number and len(reg_number) > 100:
    #         return jsonify(message=constants.MESSAGE_REG_NUMBER_GREATER_THAN)
    #
    #     try:
    #         import datetime
    #         buying_date = datetime.datetime.strptime(str_buying_date, '%d/%m/%Y').date()
    #     except Exception as e:
    #         logger.exception(e)
    #         return jsonify(message=constants.MESSAGE_BUYING_DATE_FORMAT_NOT_VALID)
    #
    #     try:
    #         check_guaranty = Guaranty.query.filter(Guaranty.kd_number == kd_number).first()
    #
    #         if check_guaranty:
    #             return jsonify(message=constants.MESSAGE_KD_NUMBER_HAS_BEEN_USED)
    #
    #         if city:
    #             city = city.lower()
    #
    #         if address:
    #             address = address.lower()
    #
    #         guaranty = Guaranty(kd_number=kd_number, name=name, address=address, phone=phone,
    #                             buying_date=buying_date, store_name=store_name, store_address=store_address,
    #                             item_type=item_type, item_model=item_model, serial_number=serial_number,
    #                             reg_number=reg_number, city=city)
    #         db.session.add(guaranty)
    #         db.session.commit()
    #     except Exception as e:
    #         logger.exception(e)
    #         db.session.rollback()
    #         return jsonify(message=constants.MESSAGE_SERVER_PROBLEM)

    return jsonify(message=constants.MESSAGE_GUARANTY_ADD_SUCCESS)

# encrypt, decrypt internal
# @mod.route('/api/v2/add_warranty', methods=['POST'])
# def api_add_guaranty_v2():
#     cipher = CipherPy()
#     data = request.json
#     secret = cipher.decrypt_internal(data['data'])
#
#     import json
#     jsons = json.loads(secret)
#
#     kd_number = jsons['kd_number'] or None
#     name = jsons['name'] or None
#     address = jsons['address'] or None
#     phone = jsons['phone'] or None
#     city = jsons['city'] or None
#     str_buying_date = jsons['buying_date'] or None
#     store_name = jsons['store_name'] or None
#     store_address = jsons['store_address'] or None
#     item_type = jsons['item_type'] or None
#     item_model = jsons['item_model'] or None
#     serial_number = jsons['serial_number'] or None
#     reg_number = jsons['reg_number'] or None
#     secret = jsons['secret'] or None
#
#     secret_decrypt = filter(string.printable.__contains__, cipher.decrypt(secret))
#
#     if secret_decrypt != constants.SECRET_KEY_API:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_YOU_NOT_AUTHORIZE))
#
#     if not kd_number:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_KD_NUMBER_MUST_BE_FILLED))
#     if len(kd_number) > 100:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_KD_NUMBER_GREATER_THAN))
#     elif not name:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_NAME_MUST_BE_FILLED))
#     if len(name) > 100:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_NAME_GREATER_THAN))
#     elif not address:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_ADDRESS_MUST_BE_FILLED))
#     elif not phone:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_PHONE_MUST_BE_FILLED))
#     if len(phone) > 50:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_PHONE_GREATER_THAN))
#     elif not city:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_CITY_MUST_BE_FILLED))
#     if len(city) > 100:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_CITY_GREATER_THAN))
#     elif not str_buying_date:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_BUYING_DATE_MUST_BE_FILLED))
#     elif not store_name:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_STORE_NAME_MUST_BE_FILLED))
#     if len(store_name) > 100:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_STORE_NAME_GREATER_THAN))
#     elif not store_address:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_STORE_ADDRESS_MUST_BE_FILLED))
#     elif not item_type:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_ITEM_TYPE_MUST_BE_FILLED))
#     if len(item_type) > 100:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_ITEM_TYPE_GREATER_THAN))
#     elif not item_model:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_ITEM_MODEL_MUST_BE_FILLED))
#     if len(item_model) > 100:
#         return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_ITEM_MODEL_GREATER_THAN))
#     else:
#         if serial_number and len(serial_number) > 100:
#             return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_SERIAL_NUMBER_GREATER_THAN))
#
#         if reg_number and len(reg_number) > 100:
#             return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_REG_NUMBER_GREATER_THAN))
#
#         try:
#             import datetime
#             buying_date = datetime.datetime.strptime(str_buying_date, '%d/%m/%Y').date()
#         except Exception as e:
#             logger.exception(e)
#             return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_BUYING_DATE_FORMAT_NOT_VALID))
#
#         try:
#             check_guaranty = Guaranty.query.filter(Guaranty.kd_number == kd_number).first()
#
#             if check_guaranty:
#                 return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_KD_NUMBER_HAS_BEEN_USED))
#
#             if city:
#                 city = city.lower()
#
#             if address:
#                 address = address.lower()
#
#             guaranty = Guaranty(kd_number=kd_number, name=name, address=address, phone=phone,
#                                 buying_date=buying_date, store_name=store_name, store_address=store_address,
#                                 item_type=item_type, item_model=item_model, serial_number=serial_number,
#                                 reg_number=reg_number, city=city)
#             db.session.add(guaranty)
#             db.session.commit()
#         except Exception as e:
#             logger.exception(e)
#             db.session.rollback()
#             return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_SERVER_PROBLEM))
#
#     return jsonify(message=cipher.encrypt_internal(constants.MESSAGE_GUARANTY_ADD_SUCCESS))

# encrypt, decrypt
@csrf.exempt
@mod.route('/api/v2/add_warranty', methods=['POST'])
def api_add_guaranty_v2():
    cipher = CipherPy()
    data = request.json

    target = cipher.decrypt(data['data'])
    data = filter(string.printable.__contains__, target)

    import json
    jsons = json.loads(data)

    kd_number = jsons['kd_number'] or None
    name = jsons['name'] or None
    address = jsons['address'] or None
    phone = jsons['phone'] or None
    city = jsons['city'] or None
    str_buying_date = jsons['buying_date'] or None
    store_name = jsons['store_name'] or None
    store_address = jsons['store_address'] or None
    item_type = jsons['item_type'] or None
    item_model = jsons['item_model'] or None
    serial_number = jsons['serial_number'] or None
    reg_number = jsons['reg_number'] or None
    secret = jsons['secret'] or None

    if (kd_number in not_safe) or (name in not_safe) or (address in not_safe) or (phone in not_safe)\
            or (city in not_safe) or (str_buying_date in not_safe) or (store_name in not_safe)\
            or (store_address in not_safe) or (item_type in not_safe) or (item_model in not_safe)\
            or (serial_number in not_safe) or (reg_number in not_safe) or (secret in not_safe):
        app.logger.info('not safe')
        response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
        response.headers['X-XSS-Protection'] = '1; mode=block'
        return response

    target = cipher.decrypt(secret)
    secret_decrypt = filter(string.printable.__contains__, target)

    if secret_decrypt != constants.SECRET_KEY_API:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_YOU_NOT_AUTHORIZE))

    if not kd_number:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_KD_NUMBER_MUST_BE_FILLED))
    if len(kd_number) > 100:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_KD_NUMBER_GREATER_THAN))
    elif not name:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_NAME_MUST_BE_FILLED))
    if len(name) > 100:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_NAME_GREATER_THAN))
    elif not address:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_ADDRESS_MUST_BE_FILLED))
    elif not phone:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_PHONE_MUST_BE_FILLED))
    if len(phone) > 50:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_PHONE_GREATER_THAN))
    elif not city:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_CITY_MUST_BE_FILLED))
    if len(city) > 100:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_CITY_GREATER_THAN))
    elif not str_buying_date:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_BUYING_DATE_MUST_BE_FILLED))
    elif not store_name:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_STORE_NAME_MUST_BE_FILLED))
    if len(store_name) > 100:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_STORE_NAME_GREATER_THAN))
    elif not store_address:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_STORE_ADDRESS_MUST_BE_FILLED))
    elif not item_type:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_ITEM_TYPE_MUST_BE_FILLED))
    if len(item_type) > 100:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_ITEM_TYPE_GREATER_THAN))
    elif not item_model:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_ITEM_MODEL_MUST_BE_FILLED))
    if len(item_model) > 100:
        return jsonify(message=cipher.encrypt(constants.MESSAGE_ITEM_MODEL_GREATER_THAN))
    else:
        if serial_number and len(serial_number) > 100:
            return jsonify(message=cipher.encrypt(constants.MESSAGE_SERIAL_NUMBER_GREATER_THAN))

        if reg_number and len(reg_number) > 100:
            return jsonify(message=cipher.encrypt(constants.MESSAGE_REG_NUMBER_GREATER_THAN))

        try:
            import datetime
            buying_date = datetime.datetime.strptime(str_buying_date, '%d/%m/%Y').date()
        except Exception as e:
            logger.exception(e)
            return jsonify(message=cipher.encrypt(constants.MESSAGE_BUYING_DATE_FORMAT_NOT_VALID))

        try:
            check_guaranty = Guaranty.query.filter(Guaranty.kd_number == kd_number).first()

            if check_guaranty:
                return jsonify(message=cipher.encrypt(constants.MESSAGE_KD_NUMBER_HAS_BEEN_USED))

            if city:
                city = city.lower()

            if address:
                address = address.lower()

            guaranty = Guaranty(kd_number=kd_number, name=name, address=address, phone=phone,
                                buying_date=buying_date, store_name=store_name, store_address=store_address,
                                item_type=item_type, item_model=item_model, serial_number=serial_number,
                                reg_number=reg_number, city=city)
            db.session.add(guaranty)
            db.session.commit()
        except Exception as e:
            logger.exception(e)
            db.session.rollback()
            return jsonify(message=cipher.encrypt(constants.MESSAGE_SERVER_PROBLEM))

    return jsonify(message=cipher.encrypt(constants.MESSAGE_GUARANTY_ADD_SUCCESS))


@csrf.exempt
@mod_v2.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            req_data = request.get_json()
            data = req_data['payload']
            decode = jwt.decode(data, 'ljkhdfsaklhfjdksahlkvjhdasflkjhfdalkjshhfuiweqhrfdjkzalsksfhaligyufdaslhlfgjdlkashfoquiwyehrlashfuaiowehflqwi432ry98eayfrhuailwh4932yrhefadjkslklfhfhaslkjh827934y32hlfidafslkfaf', algorithms=['HS256'])

            kd_number = str(decode.get('kd_number'))
            name = str(decode.get('name'))
            address = str(decode.get('address'))
            phone = str(decode.get('phone'))
            city = str(decode.get('city'))
            buying_date = str(decode.get('buying_date'))
            store_name = str(decode.get('store_name'))
            store_address = str(decode.get('store_address'))
            item_type = str(decode.get('item_type'))
            item_model = str(decode.get('item_model'))
            serial_number = str(decode.get('serial_number'))
            reg_number = str(decode.get('reg_number'))

            if (kd_number in not_safe) or (name in not_safe) or (address in not_safe) or (phone in not_safe) \
                    or (city in not_safe) or (buying_date in not_safe) or (store_name in not_safe) \
                    or (store_address in not_safe) or (item_type in not_safe) or (item_model in not_safe) \
                    or (serial_number in not_safe) or (reg_number in not_safe):
                result = {'status': 'failed', 'code': 400, 'messages': 'data is not safe'}
                return Response(response=json.dumps(result), mimetype="application/json")

            guaranty = Guaranty(
                kd_number=kd_number,
                name=name,
                address=address,
                phone=phone,
                buying_date=buying_date,
                store_name=store_name,
                store_address=store_address,
                item_type=item_type,
                item_model=item_model,
                serial_number=serial_number,
                reg_number=reg_number,
                city=city
            )
            db.session.add(guaranty)
            db.session.commit()
            result = {'status': 'success', 'code': 200, 'messages': ''}
            return Response(response=json.dumps(result), mimetype="application/json")
        except IntegrityError:
            result = {'status': 'failed', 'code': 200, 'messages': 'KD No sudah ada di database'}
            return Response(response=json.dumps(result), mimetype="application/json")

    if request.method == 'GET':
        return Response('Ok')
