from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models import Folder

class NoteForm(FlaskForm):
    """Note creation/editing form"""
    title = StringField('Title', validators=[DataRequired(), Length(min=1, max=200)])
    content = TextAreaField('Content')
    folder_id = SelectField('Folder', coerce=int, choices=[(0, 'No Folder')])
    is_favorite = BooleanField('Mark as Favorite')
    submit = SubmitField('Save Note')
    
    def __init__(self, user_id=None, *args, **kwargs):
        super(NoteForm, self).__init__(*args, **kwargs)
        if user_id:
            folders = Folder.query.filter_by(user_id=user_id).all()
            self.folder_id.choices = [(0, 'No Folder')] + [(f.id, f.name) for f in folders]


