from speaklater import make_lazy_gettext as _

"""
    Crypto
"""
CRYPTO_HASH_MD5 = _("md5")
CRYPTO_HASH_SHA1 = _("sha1")
CRYPTO_HASH_SHA224 = _("sha224")
CRYPTO_HASH_SHA256 = _("sha256")
CRYPTO_HASH_SHA384 = _("sha384")
CRYPTO_HASH_SHA512 = _("sha512")


"""
    Message Error
"""

MESSAGE_SERVER_PROBLEM = "There is problem on server, please contact our administrator."
MESSAGE_SERVICE_ACCESS_NOT_ALLOWED = "You're not allowed to access this service."
MESSAGE_USERNAME_OR_PASS_NOT_VALID = "Your username or password not valid."
MESSAGE_USERNAME_MUST_BE_FILLED = "Username must be filled"
MESSAGE_USERNAME_LESS_THAN = "Username Must Be At Least 8 Characters"
MESSAGE_USERNAME_GREATER_THAN = "Username cannot more than 100 characters"
MESSAGE_USERNAME_ALREADY_EXISTS = "Your username already register"
MESSAGE_EMAIL_MUST_BE_FILLED = "Email must be filled"
MESSAGE_EMAIL_NOT_VALID = "Email not valid"
MESSAGE_EMAIL_GREATER_THAN = "Email cannot more than 100 characters"
MESSAGE_ADDRESS_MUST_BE_FILLED = "Address must be filled"
MESSAGE_PASSWORD_MUST_BE_FILLED = "Password must be filled"
MESSAGE_PASSWORD_LESS_THAN = "Password Must Be At Least 8 Characters"
MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_UPPERCASE = "Password Needs At Least 1 Uppercase"
MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_SPECIAL_CHARACTER = "Password Needs At Least 1 Special Character"
MESSAGE_PASSWORD_NEED_AT_LEAST_ONE_ALPHANUMERIC = "Password Needs At Least 1 Alphanumeric"
MESSAGE_PASSWORD_GREATER_THAN = "Your Password cannot more than 20 characters"
MESSAGE_CONFIRM_PASSWORD_MUST_BE_FILLED = "Confirm Password must be filled"
MESSAGE_CONFIRM_PASSWORD_LESS_THAN = "Confirm Password Must Be At Least 6 Characters"
MESSAGE_PASS_CONFIRM_NOT_SIMILAR = "Confirm Password not same"
MESSAGE_LEVEL_USER_MUST_BE_SELECTED = "Level User must be selected"
MESSAGE_YOU_NOT_AUTHORIZE = "You\'re not authorize"
MESSAGE_COMMENT_MUST_BE_FILLED = "Comment must be filled"
MESSAGE_CAPTCHA_NOT_VALID = "Captcha not valid"


MESSAGE_KD_NUMBER_MUST_BE_FILLED = "KD Nomor harus di isi"
MESSAGE_KD_NUMBER_GREATER_THAN = "KD Nomor tidak boleh lebih dari 100 karakter"
MESSAGE_KD_NUMBER_HAS_BEEN_USED = "KD Nomor telah di gunakan"
MESSAGE_NAME_MUST_BE_FILLED = "Nama harus di isi"
MESSAGE_NAME_GREATER_THAN = "Nama tidak boleh lebih dari 100 karakter"
MESSAGE_PHONE_MUST_BE_FILLED = "No Telepon harus di isi"
MESSAGE_PHONE_GREATER_THAN = "No Telepon tidak boleh lebih dari 50 karakter"
MESSAGE_CITY_MUST_BE_FILLED = "Kota harus di isi"
MESSAGE_CITY_GREATER_THAN = "Kota tidak boleh lebih dari 50 karakter"
MESSAGE_BUYING_DATE_MUST_BE_FILLED = "Tanggal pembelian harus di isi"
MESSAGE_BUYING_DATE_FORMAT_NOT_VALID = "format tanggal pembelihan salah (dd/MM/yyyy)"
MESSAGE_STORE_NAME_MUST_BE_FILLED = "Nama Toko harus di isi"
MESSAGE_STORE_NAME_GREATER_THAN = "Nama Toko tidak boleh lebih dari 100 karakter"
MESSAGE_STORE_ADDRESS_MUST_BE_FILLED = "Alamat Toko harus di isi"
MESSAGE_ITEM_TYPE_MUST_BE_FILLED = "Tipe Item harus di isi"
MESSAGE_ITEM_TYPE_GREATER_THAN = "Tipe Item tidak boleh lebih dari 100 karakter"
MESSAGE_ITEM_MODEL_MUST_BE_FILLED = "Model Item harus di isi"
MESSAGE_ITEM_MODEL_GREATER_THAN = "Model Item tidak boleh lebih dari 100 karakter"
MESSAGE_SN_OR_RN_MUST_BE_FILLED = "Nomor Serial dan Nomor Reg harus di isi"
MESSAGE_SERIAL_NUMBER_GREATER_THAN = "Nomor Serial tidak boleh lebih dari 100 karakter"
MESSAGE_REG_NUMBER_GREATER_THAN = "Nomor Reg tidak boleh lebih dari 100 karakter"
MESSAGE_GUARANTY_ADD_SUCCESS = "Please download new version at play store / app store: KDK Indonesia. And re-submit your warranty."
# MESSAGE_GUARANTY_ADD_SUCCESS = "Berhasil"
MESSAGE_NOT_SAFE = "Data tidak valid"
"""
    Description for log admin
"""

DESCRIPTION_LOG_USER_CREATED = "Create Account with Username"
DESCRIPTION_LOG_USER_UPDATED = "Updated Account with Username"
DESCRIPTION_LOG_USER_DELETED = "Deleted Account with Username"

DESCRIPTION_LOG_COMMENT = "Comment on"

DESCRIPTION_LOG_LOGIN = "Login"
DESCRIPTION_LOG_LOGOUT = "Logout"

DESCRIPTION_LOG_WARRANTY_SEARCH = "Search  Warranty with filter"
DESCRIPTION_LOG_WARRANTY_EXPORT = "Export to Excel"

"""
    Length Character for validation
"""

MODEL_USERNAME_MAX_LENGTH = 100
MODEL_USERNAME_MIN_LENGTH = 6
MODEL_PASSWORD_MAX_LENGTH = 25
MODEL_PASSWORD_MIN_LENGTH = 8
MODEL_EMAIL_MAX_LENGTH = 100


PAGING_PER_PAGE = 50

SECRET_KEY_API = 'cyanlabs!-_32^l2l*@nap6ezr1&d=!1qwxl&f@ew@m-!k#kmw1+ywmd05kdk'
SECRET_JWT_KEY = 'ljkhdfsaklhfjdksahlkvjhdasflkjhfdalkjshhfuiweqhrfdjkzalsksfhaligyufdaslhlfgjdlkashfoquiwyehrlashfuaiowehflqwi432ry98eayfrhuailwh4932yrhefadjkslklfhfhaslkjh827934y32hlfidafslkfaf'

ALLOWED_IMAGE_EXTENSIONS = ['png', 'jpg', 'jpeg', 'gif']
banner_path_insert = 'app/static/assets/banner/'
banner_path_view = '/static/assets/banner/'
spec_path_insert = 'app/static/assets/specification/'
spec_path_view = '/static/assets/specification/'
main_category_path_insert = 'app/static/assets/main-category/'
main_category_path_view = '/static/assets/main-category/'
sub_category_path_insert = 'app/static/assets/sub-category/'
sub_category_path_view = '/static/assets/sub-category/'
model_path_insert = 'app/static/assets/model/'
model_path_view = '/static/assets/model/'
model_dimensi_path_insert = 'app/static/assets/model/dimensi/'
model_dimensi_path_view = '/static/assets/model/dimensi/'
model_specification_path_insert = 'app/static/assets/model/specification/'
model_specification_path_view = '/static/assets/model/specification/'
model_graph_path_insert = 'app/static/assets/model/graph/'
model_graph_path_view = '/static/assets/model/graph/'
