from flask import render_template, Blueprint, request, make_response, url_for, redirect, session, g, jsonify, Response
from sqlalchemy import and_, desc, cast, Date
from wtforms.validators import Email, ValidationError
from app import app, db, recaptcha, not_safe
from app.accounts.models import User, LevelUser, LogAdmin
from app.common import constants
import logging
import re
from app.common.decorators import requires_login, nocache

logger = logging.getLogger(__name__)


@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user_id' in session:
        return redirect(url_for('guaranty.guaranty_search'))

    if request.method == 'POST':
        if not recaptcha.verify():
            response = make_response(render_template('login.html', messages=constants.MESSAGE_CAPTCHA_NOT_VALID))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        username = request.form.get('username', None)
        password = request.form.get('password', None)

        if username in not_safe:
            app.logger.info('not safe')
            response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        if not username:
            response = make_response(render_template('login.html', messages=constants.MESSAGE_USERNAME_MUST_BE_FILLED))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response
        elif not password:
            response = make_response(render_template('login.html', messages=constants.MESSAGE_PASSWORD_MUST_BE_FILLED))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        user = User.query.filter_by(username=username.lower()).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            from app.common.util import PixUtil
            admin = user.username
            PixUtil.generate_log(admin, constants.DESCRIPTION_LOG_LOGIN)
            return redirect(url_for('guaranty.guaranty_search'))
        else:
            response = make_response(render_template('login.html', messages=constants.MESSAGE_USERNAME_OR_PASS_NOT_VALID))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

    elif request.method == 'GET':
        response = make_response(render_template('login.html'))
        response.headers['X-XSS-Protection'] = '1; mode=block'
        return response


@app.route('/logout')
def logout():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    try:
        from app.common.util import PixUtil
        user_id = session['user_id']
        user = User.query.filter_by(id=user_id).first()
        PixUtil.generate_log(user.username, constants.DESCRIPTION_LOG_LOGOUT)
        session.pop('user_id', None)
        return redirect(url_for('index'))
    except Exception as (e):
        logger.exception(e)


mod = Blueprint('accounts', __name__, url_prefix='/accounts')


@mod.before_request
def before_request():
    """
    pull user's profile from the database before every request are treated
    """
    g.user = None
    if 'user_id' in session:
        g.user = User.query.get(session['user_id'])


@mod.route('/', methods=['PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/<int:page>', methods=['PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/check_username', methods=['GET', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/check_password', methods=['GET', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/log', methods=['POST', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
@mod.route('/log/<int:page>', methods=['POST', 'PUT', 'PATCH', 'OPTIONS', 'DELETE', 'HEAD'])
def not_allowed(*args, **kwargs):
    return Response('', status=405)


@mod.route('/check_username', methods=['POST'])
@requires_login
def check_username():
    if request.method == 'POST' and request.is_xhr:
        username = request.form.get('username', None)
        accountid = g.user.id
        # accountid = request.form.get('accountid', None)

        if username in not_safe:
            app.logger.info('not safe')
            response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        try:
            accountid = int(accountid)
        except Exception as e:
            logger.exception(e)
            accountid = None

        if username:
            user = db.session.query(User).filter_by(username=username).first()

            if user:
                if accountid is None:
                    return Response(response=constants.MESSAGE_USERNAME_ALREADY_EXISTS,
                                    status=200, mimetype="application/json")
                elif user.id == int(accountid):
                    return Response(response="true",
                                    status=200, mimetype="application/json")
                else:
                    return Response(response=constants.MESSAGE_USERNAME_ALREADY_EXISTS,
                                    status=200, mimetype="application/json")
            else:
                return Response(response="true",
                                status=200, mimetype="application/json")
        else:
            return Response(response=constants.MESSAGE_SERVER_PROBLEM,
                            status=200, mimetype="application/json")
    else:
        return Response(response="",
                        status=200, mimetype="application/json")


@mod.route('/check_password', methods=['POST'])
@requires_login
def check_password():
    if request.method == 'POST' and request.is_xhr:
        password = request.form.get('password', None)

        if password:
            if len(password) > constants.MODEL_PASSWORD_MAX_LENGTH:
                return Response(response=constants.MESSAGE_PASSWORD_GREATER_THAN,
                                status=200, mimetype="application/json")
            elif len(password) < constants.MODEL_PASSWORD_MIN_LENGTH:
                return Response(response=constants.MESSAGE_PASSWORD_LESS_THAN,
                                status=200, mimetype="application/json")
            elif password.islower() is True:
                return Response(response=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_UPPERCASE,
                                status=200, mimetype="application/json")
            elif bool(set('[~!@#$%^&*()_+{}":;\']+$').intersection(password)) is False:
                return Response(response=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_SPECIAL_CHARACTER,
                                status=200, mimetype="application/json")
            elif bool(re.search(r'\d', password)) is False:
                return Response(response=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_ALPHANUMERIC,
                                status=200, mimetype="application/json")
            else:
                return Response(response="true", status=200, mimetype="application/json")
        else:
            return Response(response=constants.MESSAGE_SERVER_PROBLEM,
                            status=200, mimetype="application/json")
    else:
        return Response(response="",
                        status=200, mimetype="application/json")


@mod.route('/', methods=['GET', 'POST'], defaults={'page': 1})
@mod.route('/<int:page>', methods=['GET', 'POST'])
@requires_login
@nocache
def accounts(page):
    user = g.user
    super_user = user.level_user_id == 1

    if not super_user:
        return redirect(url_for('index'))

    if request.method == 'POST':
        accountid = request.form.get('accountId', None)
        username = request.form.get('username', None)
        email = request.form.get('email', None)
        password = request.form.get('pass', None)
        password2 = request.form.get('pass2', None)
        leveluserid = request.form.get('leveluser', None)
        address = request.form.get('address', None)
        action = request.form.get('typeAction', None)

        if (username in not_safe) or (accountid in not_safe) or (email in not_safe) or (password in not_safe)\
                or (password2 in not_safe) or (leveluserid in not_safe) or (address in not_safe) \
                or (action in not_safe):
            app.logger.info('not safe')
            response = make_response(render_template('login.html', messages=constants.MESSAGE_NOT_SAFE))
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response

        if action == "DELETE":
            if not accountid:
                return redirect(url_for('.accounts', messages=constants.MESSAGE_SERVER_PROBLEM))

            try:
                user = db.session.query(User).get(accountid)
                db.session.delete(user)
                db.session.commit()
                from app.common.util import PixUtil
                admin = g.user
                PixUtil.generate_log(admin.username, user.username, constants.DESCRIPTION_LOG_USER_DELETED)
            except Exception as e:
                logger.exception(e)
                db.session.rollback()

        if not username:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_USERNAME_MUST_BE_FILLED))
        elif len(username) > constants.MODEL_USERNAME_MAX_LENGTH:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_USERNAME_GREATER_THAN))
        elif len(username) < constants.MODEL_USERNAME_MIN_LENGTH:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_USERNAME_LESS_THAN))
        elif not email:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_EMAIL_MUST_BE_FILLED))
        elif not email.strip():
            return redirect(url_for('.accounts', messages=constants.MESSAGE_EMAIL_MUST_BE_FILLED))
        elif len(email) > constants.MODEL_EMAIL_MAX_LENGTH:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_EMAIL_GREATER_THAN))

        try:
            Email(email)
        except ValidationError as ve:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_EMAIL_NOT_VALID))

        var_level_user = None
        if leveluserid:
            try:
                var_level_user = db.session.query(LevelUser).get(leveluserid)
            except Exception as e:
                logger.exception(e)
                return redirect(url_for('.accounts', messages=constants.MESSAGE_LEVEL_USER_MUST_BE_SELECTED))

        if not var_level_user:
            return redirect(url_for('.accounts', messages=constants.MESSAGE_LEVEL_USER_MUST_BE_SELECTED))

        if action == "UPDATE":
            if not accountid:
                return redirect(url_for('.accounts', messages=constants.MESSAGE_SERVER_PROBLEM))

            if password:
                if len(password) > constants.MODEL_PASSWORD_MAX_LENGTH:
                    return redirect(url_for('.accounts', messages=constants.MESSAGE_PASSWORD_GREATER_THAN))
                elif not (password == password2):
                    return redirect(url_for('.accounts', messages=constants.MESSAGE_PASS_CONFIRM_NOT_SIMILAR))
                elif len(password) < constants.MODEL_PASSWORD_MIN_LENGTH:
                    return redirect(url_for('.accounts', messages=constants))
                elif password.islower() is True:
                    return redirect(url_for('.accounts',
                                            messages=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_UPPERCASE))
                elif bool(set('[~!@#$%^&*()_+{}":;\']+$').intersection(password)) is False:
                    return redirect(url_for('.accounts',
                                            messages=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_SPECIAL_CHARACTER))
                elif bool(re.search(r'\d', password)) is False:
                    return redirect(url_for('.accounts',
                                            messages=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_ALPHANUMERIC))

            try:
                user = db.session.query(User).get(accountid)
                user.username = username
                user.email = email
                user.address = address
                user.level_user = var_level_user

                from datetime import datetime

                user.updated_at = datetime.utcnow()

                if password:
                    from app.common.util import PixUtil

                    password = PixUtil.generate_hash_sha256(password + user.get_salt())
                    user.password = password

                db.session.add(user)
                db.session.commit()
                from app.common.util import PixUtil
                admin = g.user
                PixUtil.generate_log(admin.username, username, constants.DESCRIPTION_LOG_USER_UPDATED)
            except Exception as e:
                logger.exception(e)
                db.session.rollback()
        elif action == "CREATE":
            if not password:
                return redirect(url_for('.accounts', messages=constants.MESSAGE_PASSWORD_MUST_BE_FILLED))
            elif len(password) > constants.MODEL_PASSWORD_MAX_LENGTH:
                return redirect(url_for('.accounts', messages=constants.MESSAGE_PASSWORD_GREATER_THAN))
            elif not (password == password2):
                return redirect(url_for('.accounts', messages=constants.MESSAGE_PASS_CONFIRM_NOT_SIMILAR))
            elif len(username) < constants.MODEL_USERNAME_MIN_LENGTH:
                return redirect(url_for('.accounts', messages=constants.MESSAGE_USERNAME_LESS_THAN))
            elif len(password) < constants.MODEL_PASSWORD_MIN_LENGTH:
                return redirect(url_for('.accounts', messages=constants))
            elif password.islower() is True:
                return redirect(url_for('.accounts',
                                        messages=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_UPPERCASE))
            elif bool(set('[~!@#$%^&*()_+{}":;\']+$').intersection(password)) is False:
                return redirect(url_for('.accounts',
                                        messages=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_SPECIAL_CHARACTER))
            elif bool(re.search(r'\d', password)) is False:
                return redirect(url_for('.accounts',
                                        messages=constants.MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_ALPHANUMERIC))

            try:
                user = User(username=username, password=password, email=email, address=address,
                            level_user=var_level_user)
                db.session.add(user)
                db.session.commit()
                from app.common.util import PixUtil
                admin = g.user
                PixUtil.generate_log(admin.username, username, constants.DESCRIPTION_LOG_USER_CREATED)
            except Exception as e:
                logger.exception(e)
                db.session.rollback()

    # users = db.session.query(User).all()
    pagination = User.query.order_by(desc(User.id)).paginate(page, constants.PAGING_PER_PAGE)
    users = pagination.items
    level_users = db.session.query(LevelUser).all()

    response = make_response(render_template('accounts/accounts.html', users=users, level_users=level_users, pagination=pagination,
                           super_user=super_user))
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response


@mod.route('/log', methods=['GET'], defaults={'page': 1})
@mod.route('/log/<int:page>', methods=['GET'])
@requires_login
@nocache
def log_view(page):
    user = g.user
    super_user = user.level_user_id == 1

    if not super_user:
        return redirect(url_for('index'))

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
            return redirect(url_for('.log_view'))

        try:
            pagination = LogAdmin.query.\
                filter(cast(LogAdmin.created_at, Date).between(from_date, to_date)).\
                order_by(desc(LogAdmin.id)).paginate(page, constants.PAGING_PER_PAGE)
            log_admin = pagination.items
        except Exception as e:
            logger.exception(e)
            pagination = LogAdmin.query.\
                filter(cast(LogAdmin.created_at, Date).between(from_date, to_date)).\
                order_by(desc(LogAdmin.id)).paginate(1, constants.PAGING_PER_PAGE)
            log_admin = pagination.items
    else:
        try:
            pagination = LogAdmin.query.order_by(desc(LogAdmin.id)).paginate(page, constants.PAGING_PER_PAGE)
            log_admin = pagination.items
        except Exception as e:
            logger.exception(e)
            pagination = LogAdmin.query.order_by(desc(LogAdmin.id)).paginate(1, constants.PAGING_PER_PAGE)
            log_admin = pagination.items

    response = make_response(render_template('accounts/log_view.html', log_admin=log_admin, pagination=pagination,
                           super_user=super_user))
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response
