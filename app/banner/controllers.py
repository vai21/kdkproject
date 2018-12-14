import json
import os

from flask import Blueprint, request, Response, render_template, url_for, redirect, session, g
from sqlalchemy import desc
from sqlalchemy.orm.exc import NoResultFound
from werkzeug.utils import secure_filename

from app import db
from app.accounts.models import User
from app.banner.models import Banner, BannerVersion, SpecificationVersion, Specification
from app.common import constants
from app.common.decorators import allowed_file, requires_login

mod = Blueprint('banner', __name__, url_prefix='/api/v2/banner')
mod_view = Blueprint('banner_view', __name__, url_prefix='/banner')
mod_pp = Blueprint('pp', __name__, url_prefix='/privacy-policy')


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
        delete = request.args.get('delete')
        delete_spec = request.args.get('delete-spec')
        if delete:
            try:
                id = request.args.get('id')
                result = Banner.query.filter_by(id=id).first()
                filename = result.src
                if os.path.exists('app' + str(filename)):
                    os.remove('app' + str(filename))
                Banner.query.filter_by(id=id).delete()
                db.session.commit()

                version = BannerVersion.query.order_by(BannerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = BannerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('banner_view.index', super_user=super_user))
            except:
                return redirect(url_for('banner_view.index', super_user=super_user, message='Can not process'))
        elif delete_spec:
            try:
                id = request.args.get('id')
                result = Specification.query.filter_by(id=id).first()
                filename = result.src
                if os.path.exists('app' + str(filename)):
                    os.remove('app' + str(filename))
                    Specification.query.filter_by(id=id).delete()
                db.session.commit()

                version = SpecificationVersion.query.order_by(SpecificationVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = SpecificationVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('banner_view.index', super_user=super_user))
            except:
                return redirect(url_for('banner_view.index', super_user=super_user, message='Can not process'))
        else:
            results = Banner.query.order_by(Banner.id).all()
            results_spec = Specification.query.order_by(Specification.id).all()
            return render_template('banner/index.html', super_user=super_user, results=results, results_spec=results_spec)
    elif request.method == 'POST':
        spec = request.args.get('spec')
        edit = request.args.get('edit')
        edit_spec = request.args.get('edit-spec')

        if spec:
            try:
                filename = ''
                if 'src' not in request.files:
                    print('No file part')
                file = request.files['src']
                if file.filename == '':
                    print('No selected file')
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(constants.spec_path_insert, filename))

                result = Specification(
                    name=request.form['name'],
                    src=constants.spec_path_view + filename,
                )
                db.session.add(result)
                db.session.commit()

                version = SpecificationVersion.query.order_by(SpecificationVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = SpecificationVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('banner_view.index', super_user=super_user))

            except:
                return redirect(url_for('banner_view.index', super_user=super_user, message='Can not process'))
        elif edit:
            try:
                id = request.form['id']
                file = request.files['src']
                if file.filename == '':
                    print('No file part')
                    result = Banner.query.filter_by(id=id).first()
                    result.name = request.form['name']
                    db.session.add(result)
                    db.session.commit()
                else:
                    if file and allowed_file(file.filename):
                        filename = secure_filename(file.filename)
                        file.save(os.path.join(constants.banner_path_insert, filename))

                        result = Banner.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.src = constants.banner_path_view + filename
                        db.session.add(result)
                        db.session.commit()

                version = BannerVersion.query.order_by(BannerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = BannerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('banner_view.index', super_user=super_user))

            except:
                return redirect(url_for('banner_view.index', super_user=super_user, message='Can not process'))
        elif edit_spec:
            try:
                id = request.form['id']
                file = request.files['src']
                if file.filename == '':
                    print('No file part')
                    result = Specification.query.filter_by(id=id).first()
                    result.name = request.form['name']
                    db.session.add(result)
                    db.session.commit()
                else:
                    if file and allowed_file(file.filename):
                        filename = secure_filename(file.filename)
                        file.save(os.path.join(constants.spec_path_insert, filename))

                        result = Specification.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.src = constants.spec_path_view + filename
                        db.session.add(result)
                        db.session.commit()

                version = SpecificationVersion.query.order_by(SpecificationVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = SpecificationVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('banner_view.index', super_user=super_user))

            except:
                return redirect(url_for('banner_view.index', super_user=super_user, message='Can not process'))
        else:
            try:
                filename = ''
                if 'src' not in request.files:
                    print('No file part')
                file = request.files['src']
                if file.filename == '':
                    print('No selected file')
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(constants.banner_path_insert, filename))

                result = Banner(
                    name=request.form['name'],
                    src=constants.banner_path_view + filename,
                )
                db.session.add(result)
                db.session.commit()

                version = BannerVersion.query.order_by(BannerVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = BannerVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('banner_view.index', super_user=super_user))

            except:
                return redirect(url_for('banner_view.index', super_user=super_user, message='Can not process'))


mod_spec = Blueprint('spec', __name__, url_prefix='/api/v2/spec')
mod_spec_view = Blueprint('spec_view', __name__, url_prefix='/spec')


@mod_spec.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    try:
        version_result_current = SpecificationVersion.query.order_by(desc(SpecificationVersion.id)).first()
        if int(version) == int(version_result_current.version):
            response = {'status': 'failed', 'code': 200, 'messages': 'Version already satisfied'}
        else:
            try:
                res = []
                results = Specification.query.all()
                for result in results:
                    res.append({
                        'id': result.id,
                        'name': result.name,
                        'src': result.src
                    })
                response = {
                    'status': 'success',
                    'code': 200,
                    'messages': '',
                    'results': res,
                    'version': version_result_current.version
                }
            except:
                response = {'status': 'failed', 'code': 200, 'messages': ''}
    except NoResultFound:
        response = {'status': 'failed', 'code': 200, 'messages': 'Version not found'}
    return Response(response=json.dumps(response), mimetype="application/json")


@mod_pp.route('/', methods=['GET'])
def index():

    return render_template('banner/pp.html')
