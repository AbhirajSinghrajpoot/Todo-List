from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# Flask app setup
app = Flask(__name__)

# DB config - directly project folder me
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class TodoList(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    todos = db.relationship('Todo', backref='todolist', lazy=True)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    list_id = db.Column(db.Integer, db.ForeignKey('todo_list.id'), nullable=False)

# Auto-create tables
with app.app_context():
    db.create_all()

# Routes
@app.route('/', methods=['GET', 'POST'])
def home():
    # Default: latest list
    current_list = TodoList.query.order_by(TodoList.date_created.desc()).first()
    if not current_list:
        current_list = TodoList(name="List 1")
        db.session.add(current_list)
        db.session.commit()
    return redirect(url_for('view_list', list_id=current_list.id))

@app.route('/list/<int:list_id>', methods=['GET', 'POST'])
def view_list(list_id):
    current_list = TodoList.query.get_or_404(list_id)

    if request.method == "POST":
        title = request.form.get("title")
        desc = request.form.get("desc")
        todo = Todo(title=title, desc=desc, list_id=current_list.id)
        db.session.add(todo)
        db.session.commit()

    todos = Todo.query.filter_by(list_id=current_list.id).all()
    all_lists = TodoList.query.order_by(TodoList.date_created.desc()).all()
    return render_template("index.html", todos=todos, list_name=current_list.name, all_lists=all_lists, current_list=current_list)

@app.route('/new_list')
def new_list():
    list_count = TodoList.query.count() + 1
    newlist = TodoList(name=f"List {list_count}")
    db.session.add(newlist)
    db.session.commit()
    return redirect(url_for('view_list', list_id=newlist.id))

@app.route('/delete/<int:todo_id>')
def delete(todo_id):
    todo = Todo.query.get_or_404(todo_id)
    list_id = todo.list_id
    db.session.delete(todo)
    db.session.commit()
    return redirect(url_for('view_list', list_id=list_id))

@app.route('/update/<int:todo_id>', methods=['GET', 'POST'])
def update(todo_id):
    todo = Todo.query.get_or_404(todo_id)
    if request.method == "POST":
        todo.title = request.form.get("title")
        todo.desc = request.form.get("desc")
        db.session.commit()
        return redirect(url_for('view_list', list_id=todo.list_id))
    return render_template("update.html", todo=todo)

if __name__ == '__main__':
    app.run(debug=False, port=8000)
