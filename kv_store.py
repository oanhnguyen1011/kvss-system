# kv_store.py
from flask_sqlalchemy import SQLAlchemy
from flask import Flask

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///kvss.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app

class KeyValue(db.Model):
    __tablename__ = "key_value"
    key = db.Column(db.String(50), primary_key=True)
    value = db.Column(db.String(255), nullable=False)

def put_key(key, value):
    kv = KeyValue.query.get(key)
    created = False
    if kv:
        kv.value = value
    else:
        kv = KeyValue(key=key, value=value)
        db.session.add(kv)
        created = True
    db.session.commit()
    return created

def get_key(key):
    kv = KeyValue.query.get(key)
    return kv.value if kv else None

def delete_key(key):
    kv = KeyValue.query.get(key)
    if not kv:
        return False
    db.session.delete(kv)
    db.session.commit()
    return True

def get_all_keys():
    return {kv.key: kv.value for kv in KeyValue.query.all()}
