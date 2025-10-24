from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, TextAreaField, BooleanField, SelectField, SelectMultipleField, DecimalField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange, EqualTo

class RoleForm(FlaskForm):
    name = StringField('Tên vai trò (code)', validators=[DataRequired(), Length(max=50)])
    display_name = StringField('Tên hiển thị', validators=[Length(max=100)])
    description = TextAreaField('Mô tả')
    permissions = SelectMultipleField('Quyền hạn', coerce=int)
    submit = SubmitField('Lưu')


class PermissionForm(FlaskForm):
    name = StringField('Tên quyền (code)', validators=[DataRequired(), Length(max=100)])
    display_name = StringField('Tên hiển thị', validators=[Length(max=150)])
    description = TextAreaField('Mô tả')
    resource = StringField('Tài nguyên', validators=[Length(max=50)])
    action = StringField('Hành động', validators=[Length(max=50)])
    submit = SubmitField('Lưu')


class PlanForm(FlaskForm):
    name = StringField('Tên gói (code)', validators=[DataRequired(), Length(max=50)])
    display_name = StringField('Tên hiển thị', validators=[Length(max=100)])
    description = TextAreaField('Mô tả')
    price = DecimalField('Giá', validators=[DataRequired(), NumberRange(min=0)], places=2)
    currency = StringField('Tiền tệ', validators=[Length(max=3)], default='USD')
    duration_days = IntegerField('Thời hạn (ngày)', validators=[DataRequired(), NumberRange(min=1)])
    is_active = BooleanField('Kích hoạt')
    max_users = IntegerField('Số người dùng tối đa', validators=[Optional()])
    features = SelectMultipleField('Tính năng', coerce=int)
    submit = SubmitField('Lưu')


class FeatureForm(FlaskForm):
    code = StringField('Mã tính năng', validators=[DataRequired(), Length(max=50)])
    name = StringField('Tên tính năng', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Mô tả')
    is_active = BooleanField('Kích hoạt')
    submit = SubmitField('Lưu')


class UserRoleForm(FlaskForm):
    roles = SelectMultipleField('Vai trò', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Cập nhật')

class UserCreateForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Length(max=120)])
    username = StringField('Username', validators=[Optional(), Length(max=80)])
    first_name = StringField('Họ', validators=[Optional(), Length(max=50)])
    last_name = StringField('Tên', validators=[Optional(), Length(max=50)])
    password = PasswordField('Mật khẩu', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Xác nhận mật khẩu', validators=[
        DataRequired(),
        EqualTo('password', message='Mật khẩu không khớp')
    ])
    roles = SelectMultipleField('Vai trò', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Tạo người dùng')