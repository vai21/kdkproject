import json

from flask import Blueprint, Response, request, render_template
from sqlalchemy import desc
from sqlalchemy.orm.exc import NoResultFound

from app.catalog.models import MainCategory, SubCategory, Model, CatalogVersion
from app import db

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
                            'image': result_sub_category_industry.name,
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


@mod_view.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        main_categories = MainCategory.query.order_by(MainCategory.id).all()
        sub_categories = db.session.query(SubCategory, MainCategory)\
            .filter(SubCategory.maincategory == MainCategory.id).order_by(SubCategory.id).all()
        models = db.session.query(Model, SubCategory)\
            .filter(Model.subcategory == SubCategory.id).order_by(Model.id).all()
        return render_template('catalog/index.html', main_categories=main_categories, sub_categories=sub_categories,
                               models=models)
