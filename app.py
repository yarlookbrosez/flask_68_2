from flask import Flask, redirect, render_template, request, session, url_for
import mysql.connector

app = Flask(__name__)
app.config['SECRET_KEY'] = 'gggasdasdasdrfsakjjoia'

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = ''
DB_NAME = 'flower_db'


def get_db():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


@app.route('/home')
def home():
    return render_template('home.html')


# READ
@app.route('/')
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM flowers ORDER BY created_date DESC")
    flowers = cursor.fetchall()
    db.close()

    alert_message = {
        'status': session.pop('alert_status', None),
        'message': session.pop('alert_message', None)
    }

    return render_template(
        'index.html',
        flowers=flowers,
        alert_message=alert_message
    )


# CREATE (form)
@app.route('/create')
def create():
    return render_template('create.html')


# CREATE (store)
@app.route('/store', methods=['POST'])
def store():
    flower_name = request.form.get('flower_name')
    flower_price = float(request.form.get('flower_price', 0))
    flower_place = request.form.get('flower_place')
    flower_description = request.form.get('flower_description')

    db = get_db()
    cursor = db.cursor()
    sql = """
        INSERT INTO flowers
        (flower_name, flower_price, flower_place, flower_description)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (
        flower_name,
        flower_price,
        flower_place,
        flower_description
    ))
    db.commit()
    db.close()

    session['alert_status'] = 'success'
    session['alert_message'] = 'Flower added successfully!'
    return redirect(url_for('index'))


# EDIT (form)
@app.route('/edit/<int:flower_id>')
def edit(flower_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM flowers WHERE id=%s", (flower_id,))
    flower = cursor.fetchone()
    db.close()

    if not flower:
        session['alert_status'] = 'fail'
        session['alert_message'] = 'Flower not found!'
        return redirect('/')

    return render_template('edit.html', flower=flower)


# UPDATE
@app.route('/update/<int:flower_id>', methods=['POST'])
def update(flower_id):
    flower_name = request.form.get('flower_name')
    flower_price = float(request.form.get('flower_price', 0))
    flower_place = request.form.get('flower_place')
    flower_description = request.form.get('flower_description')

    db = get_db()
    cursor = db.cursor()
    sql = """
        UPDATE flowers
        SET flower_name=%s,
            flower_price=%s,
            flower_place=%s,
            flower_description=%s
        WHERE id=%s
    """
    cursor.execute(sql, (
        flower_name,
        flower_price,
        flower_place,
        flower_description,
        flower_id
    ))
    db.commit()
    db.close()

    session['alert_status'] = 'success'
    session['alert_message'] = 'Flower updated successfully!'
    return redirect('/')


# DELETE
@app.route('/delete/<int:flower_id>')
def delete(flower_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM flowers WHERE id=%s", (flower_id,))
    db.commit()
    db.close()

    session['alert_status'] = 'success'
    session['alert_message'] = 'Flower deleted successfully!'
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)
