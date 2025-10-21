from flask import Flask, render_template, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'study_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    deadline = db.Column(db.String(100), nullable=False)
    completed = db.Column(db.Boolean, default=False)

@app.route('/')
def index():
    tasks = Task.query.all()
    current_time = datetime.now()
    for task in tasks:
        try:
            deadline_time = datetime.strptime(task.deadline, '%Y-%m-%dT%H:%M')
            if not task.completed and deadline_time < current_time:
                flash(f"⚠️ Deadline missed for: {task.title}", "warning")
        except:
            flash(f"⚠️ Invalid date format in task: {task.title}", "danger")
    return render_template('index.html', tasks=tasks)

@app.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        subject = request.form['subject']
        deadline = request.form['deadline']

        if not title or not subject or not deadline:
            flash("⚠️ Please fill in all fields!", "danger")
            return redirect('/add')

        new_task = Task(title=title, subject=subject, deadline=deadline)
        db.session.add(new_task)
        db.session.commit()
        flash("✅ Task added successfully!", "success")
        return redirect('/')

    return render_template('add_task.html')

@app.route('/complete/<int:id>')
def complete_task(id):
    task = Task.query.get(id)
    task.completed = True
    db.session.commit()
    flash("✅ Task marked as completed!", "success")
    return redirect('/')

@app.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get(id)
    db.session.delete(task)
    db.session.commit()
    flash("🗑️ Task deleted successfully!", "info")
    return redirect('/')

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
