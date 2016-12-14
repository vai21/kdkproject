# from wtforms import Form, PasswordField, SubmitField, StringField, validators
# from app.accounts.models import User
#
#
# class LoginForm(Form):
#     username = StringField("Username", [validators("Please enter your username.")])
#     password = PasswordField('Password', [validators("Please enter a password.")])
#     submit = SubmitField("Login")
#
#     def __init__(self, *args, **kwargs):
#         Form.__init__(self, *args, **kwargs)
#
#     def validate(self):
#         if not Form.validate(self):
#             return False, None
#
#         user = User.query.filter_by(username=self.username.data.lower()).first()
#         if user and user.check_password(self.password.data):
#             return True, user
#         else:
#             self.username.errors.append("Invalid e-mail or password")
#             return False, None