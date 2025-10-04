from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ddp_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ddp.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed extensions
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'webm', 'ogg'}
ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'ogg'}

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database models
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    contents = db.relationship('Content', backref='author', lazy=True)
    comments = db.relationship('Comment', backref='author', lazy=True)
    likes = db.relationship('Like', backref='user', lazy=True)

class Content(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    file_path = db.Column(db.String(255))
    file_type = db.Column(db.String(20))  # 'image', 'video', 'audio', 'text'
    text_content = db.Column(db.Text)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    is_public = db.Column(db.Boolean, default=True)
    is_pinned = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    comments = db.relationship('Comment', backref='content', lazy=True, cascade='all, delete-orphan')
    likes = db.relationship('Like', backref='content', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content_text = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'))
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy=True)

class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    date_liked = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'content_id', name='_user_content_uc'),)

# Forms
class RegisterForm(FlaskForm):
    username = StringField('用户名', validators=[InputRequired(), Length(min=4, max=20)])
    password = PasswordField('密码', validators=[InputRequired(), Length(min=8, max=80)])
    submit = SubmitField('注册')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('该用户名已被注册，请选择其他用户名。')

class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[InputRequired(), Length(min=4, max=20)])
    password = PasswordField('密码', validators=[InputRequired(), Length(min=8, max=80)])
    submit = SubmitField('登录')

# Helper functions
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

def get_file_type(filename):
    if allowed_file(filename, ALLOWED_IMAGE_EXTENSIONS):
        return 'image'
    elif allowed_file(filename, ALLOWED_VIDEO_EXTENSIONS):
        return 'video'
    elif allowed_file(filename, ALLOWED_AUDIO_EXTENSIONS):
        return 'audio'
    return None

# Routes
@app.route('/')
def home():
    # Get all public and pinned contents
    pinned_contents = Content.query.filter_by(is_public=True, is_pinned=True).order_by(Content.date_posted.desc()).all()
    public_contents = Content.query.filter_by(is_public=True, is_pinned=False).order_by(Content.date_posted.desc()).all()
    
    # Combine pinned and public contents
    contents = pinned_contents + public_contents
    
    return render_template('home.html', contents=contents)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        new_user = User(username=form.username.data, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('注册成功！请登录。', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash('登录失败，请检查用户名和密码。', 'danger')
            
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/profile')
@login_required
def profile():
    user_contents = Content.query.filter_by(user_id=current_user.id).order_by(Content.date_posted.desc()).all()
    return render_template('profile.html', contents=user_contents)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        is_public = request.form.get('is_public') == 'on'
        text_content = request.form.get('text_content')
        
        file = request.files.get('file')
        file_path = None
        file_type = None
        
        # Handle file upload if present
        if file and file.filename:
            if allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS.union(ALLOWED_VIDEO_EXTENSIONS).union(ALLOWED_AUDIO_EXTENSIONS)):
                filename = secure_filename(file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                file_type = get_file_type(filename)
            else:
                flash('不支持的文件类型', 'danger')
                return redirect(url_for('upload'))
        elif not text_content:
            flash('请上传文件或输入文本内容', 'danger')
            return redirect(url_for('upload'))
        
        # Determine content type
        if text_content and not file_path:
            file_type = 'text'
        
        new_content = Content(
            title=title,
            description=description,
            file_path=file_path,
            file_type=file_type,
            text_content=text_content,
            is_public=is_public,
            user_id=current_user.id
        )
        
        db.session.add(new_content)
        db.session.commit()
        flash('内容上传成功！', 'success')
        return redirect(url_for('profile'))
        
    return render_template('upload.html')

@app.route('/content/<int:content_id>')
def content_detail(content_id):
    content = Content.query.get_or_404(content_id)
    if not content.is_public and content.author != current_user and not current_user.is_admin:
        flash('您没有权限查看此内容', 'danger')
        return redirect(url_for('home'))
        
    # Get top-level comments (not replies)
    comments = Comment.query.filter_by(content_id=content_id, parent_id=None).order_by(Comment.date_posted.desc()).all()
    
    # Check if current user liked this content
    liked = False
    if current_user.is_authenticated:
        liked = Like.query.filter_by(user_id=current_user.id, content_id=content_id).first() is not None
        
    return render_template('content_detail.html', content=content, comments=comments, liked=liked)

@app.route('/content/<int:content_id>/delete', methods=['POST'])
@login_required
def delete_content(content_id):
    content = Content.query.get_or_404(content_id)
    if content.author != current_user and not current_user.is_admin:
        flash('您没有权限删除此内容', 'danger')
        return redirect(url_for('home'))
        
    # Delete file if exists
    if content.file_path and os.path.exists(content.file_path):
        os.remove(content.file_path)
        
    db.session.delete(content)
    db.session.commit()
    flash('内容已删除', 'success')
    
    if current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('profile'))

@app.route('/content/<int:content_id>/toggle_public', methods=['POST'])
@login_required
def toggle_public(content_id):
    content = Content.query.get_or_404(content_id)
    if content.author != current_user and not current_user.is_admin:
        flash('您没有权限修改此内容', 'danger')
        return redirect(url_for('home'))
        
    content.is_public = not content.is_public
    db.session.commit()
    flash('内容公开状态已更新', 'success')
    return redirect(url_for('profile'))

@app.route('/content/<int:content_id>/like', methods=['POST'])
@login_required
def like_content(content_id):
    content = Content.query.get_or_404(content_id)
    
    # Check if user already liked this content
    existing_like = Like.query.filter_by(user_id=current_user.id, content_id=content_id).first()
    
    if existing_like:
        # Unlike
        db.session.delete(existing_like)
        db.session.commit()
        return jsonify({'status': 'unliked', 'likes_count': len(content.likes)})
    else:
        # Like
        new_like = Like(user_id=current_user.id, content_id=content_id)
        db.session.add(new_like)
        db.session.commit()
        return jsonify({'status': 'liked', 'likes_count': len(content.likes)})

@app.route('/content/<int:content_id>/comment', methods=['POST'])
@login_required
def add_comment(content_id):
    content = Content.query.get_or_404(content_id)
    comment_text = request.form.get('comment_text')
    parent_id = request.form.get('parent_id')
    
    if comment_text:
        new_comment = Comment(
            content_text=comment_text,
            content_id=content_id,
            user_id=current_user.id,
            parent_id=parent_id if parent_id else None
        )
        db.session.add(new_comment)
        db.session.commit()
        flash('评论已添加', 'success')
    
    return redirect(url_for('content_detail', content_id=content_id))

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('您没有管理员权限', 'danger')
        return redirect(url_for('home'))
        
    users = User.query.all()
    contents = Content.query.order_by(Content.date_posted.desc()).all()
    
    return render_template('admin_dashboard.html', users=users, contents=contents)

@app.route('/admin/content/<int:content_id>/toggle_pin', methods=['POST'])
@login_required
def toggle_pin(content_id):
    if not current_user.is_admin:
        flash('您没有管理员权限', 'danger')
        return redirect(url_for('home'))
        
    content = Content.query.get_or_404(content_id)
    content.is_pinned = not content.is_pinned
    db.session.commit()
    flash('内容置顶状态已更新', 'success')
    return redirect(url_for('admin_dashboard'))

# Initialize database
with app.app_context():
    db.create_all()
    # Create admin user if not exists
    if not User.query.filter_by(username='admin').first():
        admin_password = generate_password_hash('admin123')
        admin = User(username='admin', password=admin_password, is_admin=True)
        db.session.add(admin)
        db.session.commit()

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))  # 让 Render 自动分配端口
    app.run(host='0.0.0.0', port=port, debug=True)