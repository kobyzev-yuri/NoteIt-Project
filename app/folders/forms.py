from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models import Folder

class FolderForm(FlaskForm):
    """Folder creation/editing form"""
    name = StringField('Name', validators=[DataRequired(), Length(min=1, max=100)])
    description = TextAreaField('Description')
    parent_id = SelectField('Parent Folder', coerce=int, choices=[(0, 'No Parent')])
    submit = SubmitField('Save Folder')
    
    def __init__(self, user_id=None, *args, **kwargs):
        super(FolderForm, self).__init__(*args, **kwargs)
        if user_id:
            folders = Folder.query.filter_by(user_id=user_id).all()
            self.parent_id.choices = [(0, 'No Parent')] + [(f.id, f.name) for f in folders]


