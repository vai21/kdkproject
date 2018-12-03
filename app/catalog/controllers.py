import json
import os
import time

from flask import Blueprint, Response, request, render_template, url_for, g, session
from sqlalchemy import desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import NoResultFound
from werkzeug.utils import secure_filename, redirect

from app import db
from app.accounts.models import User
from app.catalog.models import MainCategory, SubCategory, Model, CatalogVersion
from app.common import constants
from app.common.decorators import allowed_file, requires_login, get_file_extension
from app.model_made.models import ModelMade, ModelMadeVersion

mod = Blueprint('catalog', __name__, url_prefix='/api/v2/category')
mod_view = Blueprint('catalog_view', __name__, url_prefix='/catalog')


@mod.route('/', methods=['GET'])
def index():
    version = request.args.get('version')
    try:
        version_result_current = CatalogVersion.query.order_by(desc(CatalogVersion.id)).first()
        if int(version) == int(version_result_current.version):
            result = {'status': 'failed', 'code': 200, 'messages': 'Version already satisfied'}
        else:
            try:
                res_main_category = []
                results_main_category = MainCategory.query.all()

                for result_main_category in results_main_category:
                    res_sub_category_home = []
                    res_sub_category_industry = []
                    results_sub_category_home = SubCategory.query.filter_by(maincategory=result_main_category.id,
                                                                            type="Home") \
                        .all()
                    results_sub_category_industry = SubCategory.query.filter_by(maincategory=result_main_category.id,
                                                                                type="Industry").all()
                    for result_sub_category_home in results_sub_category_home:
                        res_model_home = []
                        results_model_home = Model.query.filter_by(subcategory=result_sub_category_home.id)
                        for result_model_home in results_model_home:
                            res_model_home.append({
                                'id': result_model_home.id,
                                'name': result_model_home.name,
                                'product_detail': {
                                    'image': result_model_home.image,
                                    'description': result_model_home.description,
                                    'dimension': result_model_home.dimension,
                                    'specification': result_model_home.specification,
                                    'graph': result_model_home.graph
                                }
                            })
                        res_sub_category_home.append({
                            'id': result_sub_category_home.id,
                            'name': result_sub_category_home.name,
                            'image': result_sub_category_home.image,
                            'models': res_model_home
                        })
                    for result_sub_category_industry in results_sub_category_industry:
                        res_model_industry = []
                        results_model_industry = Model.query.filter_by(subcategory=result_sub_category_industry.id)
                        for result_model_industry in results_model_industry:
                            res_model_industry.append({
                                'id': result_model_industry.id,
                                'name': result_model_industry.name,
                                'product_detail': {
                                    'image': result_model_industry.image,
                                    'description': result_model_industry.description,
                                    'dimension': result_model_industry.dimension,
                                    'specification': result_model_industry.specification,
                                    'graph': result_model_industry.graph
                                }
                            })
                        res_sub_category_industry.append({
                            'id': result_sub_category_industry.id,
                            'name': result_sub_category_industry.name,
                            'image': result_sub_category_industry.image,
                            'models': res_model_industry
                        })

                    res_main_category.append({
                        'id': result_main_category.id,
                        'name': result_main_category.name,
                        'image': result_main_category.image,
                        'sub_category': {'home': res_sub_category_home, 'industry': res_sub_category_industry}
                    })

                result = {
                    'status': 'success',
                    'code': 200, 'messages': '',
                    'results': res_main_category,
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
    import string
    import random

    user = g.user
    super_user = user.level_user_id == 1

    if not super_user:
        return redirect(url_for('index'))

    if request.method == 'GET':
        delete_main_category = request.args.get('delete-main-category')
        delete_sub_category = request.args.get('delete-sub-category')
        delete_model = request.args.get('delete-model')
        delete_made = request.args.get('delete-made')

        if delete_main_category:
            try:
                id = request.args.get('id')
                result = MainCategory.query.filter_by(id=id).first()
                filename = result.image
                if os.path.exists('app' + str(filename)):
                    os.remove('app' + str(filename))

                MainCategory.query.filter_by(id=id).delete()
                db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('catalog_view.index', super_user=super_user))
            except IntegrityError:
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_sub_category:
            try:
                id = request.args.get('id')
                result = SubCategory.query.filter_by(id=id).first()
                filename = result.image
                if os.path.exists('app' + str(filename)):
                    os.remove('app' + str(filename))

                SubCategory.query.filter_by(id=id).delete()
                db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('catalog_view.index', super_user=super_user))
            except IntegrityError:
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Delete Failed'))
        elif delete_model:
            try:
                id = request.args.get('id')
                result = Model.query.filter_by(id=id).first()
                image = result.image
                dimension = result.dimension
                graph = result.graph

                if os.path.exists('app' + str(image)):
                    os.remove('app' + str(image))
                if os.path.exists('app' + str(dimension)):
                    os.remove('app' + str(dimension))
                if os.path.exists('app' + str(graph)):
                    os.remove('app' + str(graph))

                Model.query.filter_by(id=id).delete()
                db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('catalog_view.index', super_user=super_user))
            except:
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif delete_made:
            try:
                id = request.args.get('id')
                ModelMade.query.filter_by(id=id).delete()
                db.session.commit()

                version = ModelMadeVersion.query.order_by(ModelMadeVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ModelMadeVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('catalog_view.index', super_user=super_user))
            except:
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        else:
            main_categories = MainCategory.query.order_by(MainCategory.id).all()
            sub_categories = db.session.query(SubCategory, MainCategory) \
                .filter(SubCategory.maincategory == MainCategory.id).order_by(SubCategory.id).all()
            models = db.session.query(Model, SubCategory) \
                .filter(Model.subcategory == SubCategory.id).order_by(Model.id).all()
            mades = ModelMade.query.order_by(ModelMade.id).all()
            subquery = db.session.query(ModelMade.model).all()
            create_mades = Model.query.filter(Model.name.notin_(subquery)).all()
            return render_template('catalog/index.html', main_categories=main_categories, sub_categories=sub_categories,
                                   models=models, mades=mades, create_mades=create_mades, super_user=super_user)
    elif request.method == 'POST':
        main_category = request.args.get('main-category')
        sub_category = request.args.get('sub-category')
        model = request.args.get('model')
        made = request.args.get('made')
        edit_main_category = request.args.get('edit-main-category')
        edit_sub_category = request.args.get('edit-sub-category')
        edit_model = request.args.get('edit-model')
        edit_made = request.args.get('edit-made')

        if main_category:
            try:
                filename = ''
                if 'image' not in request.files:
                    print('No file part')
                file = request.files['image']
                if file.filename == '':
                    print('No selected file')
                if file and allowed_file(file.filename):
                    filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                       for _ in range(6)) + '.' + get_file_extension(file.filename)
                    file.save(os.path.join(constants.main_category_path_insert, filename))

                result = MainCategory(
                    name=request.form['name'],
                    image=constants.main_category_path_view + filename,
                )
                db.session.add(result)
                db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('catalog_view.index', super_user=super_user))
            except():
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif sub_category:
            try:
                filename = ''
                if 'image' not in request.files:
                    print('No file part')
                file = request.files['image']
                if file.filename == '':
                    print('No selected file')
                if file and allowed_file(file.filename):
                    filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                       for _ in range(6)) + '.' + get_file_extension(file.filename)
                    file.save(os.path.join(constants.sub_category_path_insert, filename))

                result = SubCategory(
                    name=request.form['name'],
                    image=constants.sub_category_path_view + filename,
                    type=request.form['type'],
                    maincategory=request.form['maincategory']
                )
                db.session.add(result)
                db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('catalog_view.index', super_user=super_user))
            except():
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif edit_main_category:
            try:
                id = request.form['id']
                file = request.files['image']
                if file.filename == '':
                    print('No file part')
                    result = MainCategory.query.filter_by(id=id).first()
                    result.name = request.form['name']
                    db.session.add(result)
                    db.session.commit()
                else:
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        file.save(os.path.join(constants.main_category_path_insert, filename))

                        result = MainCategory.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.image = constants.main_category_path_view + filename
                        db.session.add(result)
                        db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('catalog_view.index', super_user=super_user))

            except():
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif edit_sub_category:
            try:
                id = request.form['id']
                file = request.files['image']
                if file.filename == '':
                    print('No file part')
                    result = SubCategory.query.filter_by(id=id).first()
                    result.name = request.form['name']
                    result.type = request.form['type']
                    result.maincategory = request.form['maincategory']

                    db.session.add(result)
                    db.session.commit()
                else:
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        file.save(os.path.join(constants.sub_category_path_insert, filename))

                        result = SubCategory.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.type = request.form['type']
                        result.maincategory = request.form['maincategory']
                        result.image = constants.sub_category_path_view + filename
                        db.session.add(result)
                        db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('catalog_view.index'))

            except():
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif edit_model:
            try:
                id = request.form['id']
                file = request.files['image']
                dimension = request.files['dimension']
                graph = request.files['graph']
                specification = request.files['specification']

                if file.filename == '' and dimension.filename == '' and graph.filename == '' and specification.filename == '':
                    print('No file part')
                    result = Model.query.filter_by(id=id).first()
                    result.name = request.form['name']
                    result.subcategory = request.form['subcategory']
                    result.description = request.form['description']

                    db.session.add(result)
                    db.session.commit()
                elif file.filename != '' and dimension.filename != '' and graph.filename != '' and specification.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        result.specification = constants.model_specification_path_view + specification_filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif file.filename != '' and dimension.filename != '' and graph.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                if file.filename != '' and dimension.filename != '' and specification.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        result.specification = constants.model_specification_path_view + specification_filename
                        db.session.add(result)
                        db.session.commit()
                elif file.filename != '' and graph.filename != '' and specification.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.specification = constants.model_specification_path_view + specification_filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif dimension.filename != '' and graph.filename != '' and specification.filename != '':
                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        result.specification = constants.model_specification_path_view + specification_filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif file.filename != '' and dimension.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        db.session.add(result)
                        db.session.commit()
                elif file.filename != '' and graph.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif dimension.filename != '' and graph.filename != '':
                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif file.filename != '' and specification.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        result.specification = constants.model_specification_path_view + specification_filename
                        db.session.add(result)
                        db.session.commit()
                elif specification.filename != '' and graph.filename != '':
                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.specification = constants.model_specification_path_view + specification_filename
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif specification.filename != '' and dimension.filename != '':
                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.specification = constants.model_specification_path_view + specification_filename
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        db.session.add(result)
                        db.session.commit()
                elif file.filename != '':
                    if file and allowed_file(file.filename):
                        filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                           for _ in range(6)) + '.' + get_file_extension(file.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(os.path.join(constants.model_path_insert, filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_path_insert, filename))
                        file.save(os.path.join(constants.model_path_insert, filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.image = constants.model_path_view + filename
                        db.session.add(result)
                        db.session.commit()
                elif dimension.filename != '':
                    if dimension and allowed_file(dimension.filename):
                        dimension_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(dimension.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_dimensi_path_insert, dimension_filename))
                        dimension.save(os.path.join(constants.model_dimensi_path_insert, dimension_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.dimension = constants.model_dimensi_path_view + dimension_filename
                        db.session.add(result)
                        db.session.commit()
                elif graph.filename != '':
                    if graph and allowed_file(graph.filename):
                        graph_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(graph.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_graph_path_insert, graph_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_graph_path_insert, graph_filename))
                        graph.save(os.path.join(constants.model_graph_path_insert, graph_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.graph = constants.model_graph_path_view + graph_filename
                        db.session.add(result)
                        db.session.commit()
                elif specification.filename != '':
                    if specification and allowed_file(specification.filename):
                        specification_filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                         for _ in range(6)) + '.' + get_file_extension(
                            specification.filename)
                        time.sleep(1)
                        check_file = os.path.isfile(
                            os.path.join(constants.model_specification_path_insert, specification_filename))
                        if check_file:
                            os.remove(os.path.join(constants.model_specification_path_insert, specification_filename))
                        specification.save(
                            os.path.join(constants.model_specification_path_insert, specification_filename))

                        result = Model.query.filter_by(id=id).first()
                        result.name = request.form['name']
                        result.subcategory = request.form['subcategory']
                        result.description = request.form['description']
                        result.specification = constants.model_specification_path_view + specification_filename
                        db.session.add(result)
                        db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('catalog_view.index', super_user=super_user))

            except():
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif model:
            try:
                if 'image' not in request.files:
                    print('No file part')
                file = request.files['image']
                if file.filename == '':
                    print('No selected file')
                if file and allowed_file(file.filename):
                    filename = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                       for _ in range(6)) + '.' + get_file_extension(file.filename)
                    file.save(os.path.join(constants.model_path_insert, filename))

                if 'dimension' not in request.files:
                    print('No file part')
                file_dimensi = request.files['dimension']
                if file_dimensi.filename == '':
                    print('No selected file')
                if file_dimensi and allowed_file(file_dimensi.filename):
                    filename_dimensi = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(file_dimensi.filename)
                    time.sleep(1)
                    file_dimensi.save(os.path.join(constants.model_dimensi_path_insert, filename_dimensi))

                if 'specification' not in request.files:
                    print('No file part')
                file_specification = request.files['specification']
                if file_specification.filename == '':
                    print('No selected file')
                if file_specification and allowed_file(file_specification.filename):
                    filename_specification = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                 for _ in range(6)) + '.' + get_file_extension(file_specification.filename)
                    time.sleep(1)
                    file_specification.save(os.path.join(constants.model_specification_path_insert, filename_specification))

                if 'graph' not in request.files:
                    print('No file part')
                file_graph = request.files['graph']
                if file_graph.filename == '':
                    print('No selected file')
                if file_graph and allowed_file(file_graph.filename):
                    filename_graph = ''.join(random.choice(string.ascii_lowercase + string.digits)
                                                     for _ in range(6)) + '.' + get_file_extension(
                        file_graph.filename)
                    time.sleep(1)
                    file_graph.save(os.path.join(constants.model_graph_path_insert, filename_graph))

                result = Model(
                    name=request.form['name'],
                    image=constants.model_path_view + filename,
                    dimension=constants.model_dimensi_path_view + filename_dimensi,
                    graph=constants.model_graph_path_view + filename_graph,
                    description=request.form['description'],
                    specification=constants.model_specification_path_view + filename_specification,
                    subcategory=request.form['subcategory']
                )
                db.session.add(result)
                db.session.commit()

                version = CatalogVersion.query.order_by(CatalogVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = CatalogVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()

                return redirect(url_for('catalog_view.index', super_user=super_user))
            except():
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif made:
            try:
                result = ModelMade(
                    model=request.form['model'],
                    madein=request.form['madein']
                )

                db.session.add(result)
                db.session.commit()

                version = ModelMadeVersion.query.order_by(ModelMadeVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ModelMadeVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('catalog_view.index', super_user=super_user))
            except:
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
        elif edit_made:
            try:
                id = request.form['id']
                result = ModelMade.query.filter_by(id=id).first()
                result.madein = request.form['madein']
                db.session.add(result)
                db.session.commit()

                version = ModelMadeVersion.query.order_by(ModelMadeVersion.id.desc()).first()
                version.current = False
                db.session.add(version)
                db.session.commit()

                new_version = int(version.version) + 1
                update = ModelMadeVersion(
                    version=new_version,
                    current=True
                )
                db.session.add(update)
                db.session.commit()
                return redirect(url_for('catalog_view.index', super_user=super_user))
            except:
                return redirect(url_for('catalog_view.index', super_user=super_user, message='Can not process'))
