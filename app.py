# app.py

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from config import Config
from models import db, SKU, Card, VSMStep, Compliance, KPIMetrics, User      # ← import VSMStep
from forms import LoginForm, RegistrationForm, ChangePasswordForm

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# -- demo user --
# class User(UserMixin):
#     id = 1
#     username = 'admin'
#     password = 'password'


@login_manager.user_loader
def load_user(user_id):
    return User() if user_id == '1' else None

@app.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid credentials','error')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET','POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        u = User(username=form.username.data)
        u.set_password(form.password.data)
        db.session.add(u)
        db.session.commit()
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/change_password', methods=['GET','POST'])
def change_password():
    form = ChangePasswordForm()

    # If the form was submitted and passes WTForms validation:
    if form.validate_on_submit():
        # Look up the user by the username they entered
        user = User.query.filter_by(username=form.username.data).first()

        if user is None:
            flash('Unknown username.', 'error')
            # fall through to rendering the form again

        elif not user.check_password(form.old_password.data):
            flash('Current password is incorrect.', 'error')
            # fall through to rendering the form again

        else:
            # Everything’s good: set new password and redirect
            user.set_password(form.new_password.data)
            db.session.commit()
            flash('Your password has been updated.', 'success')
            return redirect(url_for('login'))

    # Either a GET, or validation errors, or flashed errors above:
    return render_template('change_password.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def dashboard():
    # fetch SKUs
    skus = SKU.query.all()
    skus_data = [
        {
            'code': s.code,
            'quantity': s.quantity,
            'threshold': s.threshold,
            'freq': s.stockout_freq  # ← 传给前端
        }
        for s in skus
    ]

    # fetch VSM steps
    steps = VSMStep.query.order_by(VSMStep.id).all()
    vsm_data = [
      {'name': st.name, 'PT': st.pt, 'WT': st.wt}
      for st in steps
    ]

    # fetch 5S
    comp = Compliance.query.get(1)
    comp_data = {
        'sort': comp.avg_sort,
        'setinorder': comp.avg_setinorder,
        'shine': comp.avg_shine
    }

    # fetch KPI
    kpi = KPIMetrics.query.get(1)
    kpi_data = {
      'inv_accuracy':              kpi.inv_accuracy,
      'picking_error_rate':        kpi.picking_error_rate,
      'pdca_impl_rate':            kpi.pdca_impl_rate,
      'auto_repl_acceptance_rate': kpi.auto_repl_acceptance_rate
    }

    return render_template(
      'dashboard.html',
      skus_data=skus_data,
      vsm_steps=vsm_data,
      compliance=comp_data,
      kpi=kpi_data
    )

@app.route('/kanban')
@login_required
def kanban():
    cards = Card.query.order_by(Card.timestamp).all()
    to_rep = [c for c in cards if c.status=='To Replenish']
    if len(to_rep) >= 3:
        for c in to_rep[:3]:
            c.status = 'In Progress'
        db.session.commit()
        cards = Card.query.order_by(Card.timestamp).all()
    return render_template('kanban.html', cards=cards)

@app.route('/data', methods=['GET','POST'])
@login_required
def data():
    skus   = SKU.query.order_by(SKU.code).all()
    steps  = VSMStep.query.order_by(VSMStep.id).all()
    comp = Compliance.query.get(1)
    kpi = KPIMetrics.query.get(1)

    if request.method=='POST':
        # batch update SKUs
        for sku in skus:
            qf = f'quantity-{sku.code}'
            tf = f'threshold-{sku.code}'
            ff = f'freq-{sku.code}'
            if qf in request.form:
                sku.quantity  = int(request.form[qf])
                sku.threshold = int(request.form[tf])
                sku.stockout_freq = float(request.form.get(ff, sku.stockout_freq))

        # batch update VSM steps
        for st in steps:
            ptf = f'pt-{st.id}'
            wtf = f'wt-{st.id}'
            if ptf in request.form:
                st.pt = float(request.form[ptf])
                st.wt = float(request.form[wtf])

        # 更新全局 Compliance
        comp.avg_sort = float(request.form['avg_sort'])
        comp.avg_setinorder = float(request.form['avg_setinorder'])
        comp.avg_shine = float(request.form['avg_shine'])

        # 更新 KPIs
        kpi.inv_accuracy = float(request.form['inv_accuracy'])
        kpi.picking_error_rate = float(request.form['picking_error_rate'])
        kpi.pdca_impl_rate = float(request.form['pdca_impl_rate'])
        kpi.auto_repl_acceptance_rate = float(request.form['auto_repl_acceptance_rate'])

        db.session.commit()
        flash('All data updated.','success')
        return redirect(url_for('data'))

    return render_template('data.html',
                           skus=skus,
                           vsm_steps=steps,
                           compliance=comp,
                           kpi=kpi)

@app.route('/card/<int:card_id>/move/<string:new_status>')
@login_required
def move_card(card_id,new_status):
    c = Card.query.get_or_404(card_id)
    c.status = new_status
    db.session.commit()
    return redirect(url_for('kanban'))

@app.route('/card/<int:card_id>/delete')
@login_required
def delete_card(card_id):
    c = Card.query.get_or_404(card_id)
    db.session.delete(c)
    db.session.commit()
    return redirect(url_for('kanban'))

@app.route('/api/cards', methods=['POST'])
@login_required
def api_add_card():
    data = request.get_json() or {}
    c = Card(
      sku_code = data.get('sku_code',''),
      quantity = data.get('quantity',0),
      status   = 'To Replenish',
      notes    = ''
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'id':c.id}), 201

@app.route('/api/cards/<int:card_id>/notes', methods=['POST'])
@login_required
def api_save_notes(card_id):
    data = request.get_json() or {}
    c = Card.query.get_or_404(card_id)
    c.notes = data.get('notes','')
    db.session.commit()
    return '',204

def create_tables_and_seed():
    db.create_all()

    # seed SKUs if empty
    if SKU.query.count()==0:
        for i in range(1,21):
            db.session.add(
              SKU(code=f'SKU{i:03}',
                  quantity=50+i*2,
                  threshold=30+i)
            )
        db.session.commit()

    # seed VSM steps if empty
    if VSMStep.query.count()==0:
        initial = [
          ('Store Replenishment Trigger',0.10,0.00),
          ('Procurement Approval',0.25,0.25),
          ('Warehouse Wave Planning',0.25,1.00),
          ('Picking',0.38,22.00),
          ('Packing',0.27,0.00),
          ('Dispatch & Loading',0.20,0.00),
          ('Transport to Store',1.00,1.00),
          ('Store Receiving',0.44,0.00),
          ('Shelf Replenishment',0.27,0.00),
        ]
        for name,pt,wt in initial:
            db.session.add(VSMStep(name=name,pt=pt,wt=wt))
        db.session.commit()

    # seed Compliance 全局表
    if Compliance.query.count() == 0:
        db.session.add(Compliance(
            avg_sort=95.0,
            avg_setinorder=95.0,
            avg_shine=95.0
        ))
        db.session.commit()

    # seed KPIs if empty
    if KPIMetrics.query.count() == 0:
        db.session.add(KPIMetrics(
            inv_accuracy=96.0,
            picking_error_rate=9.0,
            pdca_impl_rate=81.0,
            auto_repl_acceptance_rate=48.0
        ))
        db.session.commit()

    # seed one admin user if empty
    if User.query.count() == 0:
        u = User(username='LAH')
        u.set_password('admin')
        db.session.add(u)
        db.session.commit()

if __name__=='__main__':
    with app.app_context():
        create_tables_and_seed()
    app.run(debug=True)