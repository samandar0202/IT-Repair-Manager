from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'it-repair-manager-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///repairs.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class RepairOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    device_model = db.Column(db.String(100), nullable=False)
    issue_description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Pending')
    technician = db.Column(db.String(100), nullable=True)
    estimated_cost = db.Column(db.Float, nullable=True)
    date_added = db.Column(db.DateTime, default=datetime.utcnow)
    date_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<RepairOrder {self.id} - {self.customer_name}>'


with app.app_context():
    db.create_all()


@app.route('/')
def index():
    status_filter = request.args.get('status', 'All')
    search_query = request.args.get('search', '')

    query = RepairOrder.query

    if status_filter != 'All':
        query = query.filter_by(status=status_filter)

    if search_query:
        query = query.filter(
            db.or_(
                RepairOrder.customer_name.ilike(f'%{search_query}%'),
                RepairOrder.device_model.ilike(f'%{search_query}%'),
                RepairOrder.phone_number.ilike(f'%{search_query}%')
            )
        )

    repairs = query.order_by(RepairOrder.date_added.desc()).all()

    # Stats for dashboard
    total = RepairOrder.query.count()
    pending = RepairOrder.query.filter_by(status='Pending').count()
    in_progress = RepairOrder.query.filter_by(status='In Progress').count()
    completed = RepairOrder.query.filter_by(status='Completed').count()

    stats = {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'completed': completed
    }

    return render_template('index.html', repairs=repairs, stats=stats,
                           status_filter=status_filter, search_query=search_query)


@app.route('/add', methods=['GET', 'POST'])
def add_repair():
    if request.method == 'POST':
        customer_name = request.form.get('customer_name', '').strip()
        phone_number = request.form.get('phone_number', '').strip()
        device_model = request.form.get('device_model', '').strip()
        issue_description = request.form.get('issue_description', '').strip()
        technician = request.form.get('technician', '').strip()
        estimated_cost = request.form.get('estimated_cost', '').strip()

        errors = []
        if not customer_name:
            errors.append('Customer name is required.')
        if not phone_number:
            errors.append('Phone number is required.')
        if not device_model:
            errors.append('Device model is required.')
        if not issue_description:
            errors.append('Issue description is required.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('add_repair.html',
                                   form_data=request.form)

        cost = None
        if estimated_cost:
            try:
                cost = float(estimated_cost)
            except ValueError:
                flash('Estimated cost must be a valid number.', 'danger')
                return render_template('add_repair.html', form_data=request.form)

        new_repair = RepairOrder(
            customer_name=customer_name,
            phone_number=phone_number,
            device_model=device_model,
            issue_description=issue_description,
            technician=technician if technician else None,
            estimated_cost=cost
        )

        db.session.add(new_repair)
        db.session.commit()
        flash(f'Repair order for {customer_name} added successfully!', 'success')
        return redirect(url_for('index'))

    return render_template('add_repair.html', form_data={})


@app.route('/update_status/<int:repair_id>', methods=['POST'])
def update_status(repair_id):
    repair = RepairOrder.query.get_or_404(repair_id)
    new_status = request.form.get('status')

    valid_statuses = ['Pending', 'In Progress', 'Completed']
    if new_status not in valid_statuses:
        flash('Invalid status provided.', 'danger')
        return redirect(url_for('index'))

    repair.status = new_status
    repair.date_updated = datetime.utcnow()
    db.session.commit()
    flash(f'Status updated to "{new_status}" for {repair.customer_name}.', 'success')
    return redirect(url_for('index'))


@app.route('/edit/<int:repair_id>', methods=['GET', 'POST'])
def edit_repair(repair_id):
    repair = RepairOrder.query.get_or_404(repair_id)

    if request.method == 'POST':
        repair.customer_name = request.form.get('customer_name', '').strip()
        repair.phone_number = request.form.get('phone_number', '').strip()
        repair.device_model = request.form.get('device_model', '').strip()
        repair.issue_description = request.form.get('issue_description', '').strip()
        repair.status = request.form.get('status', repair.status)
        repair.technician = request.form.get('technician', '').strip() or None
        estimated_cost = request.form.get('estimated_cost', '').strip()

        cost = None
        if estimated_cost:
            try:
                cost = float(estimated_cost)
            except ValueError:
                flash('Estimated cost must be a valid number.', 'danger')
                return render_template('add_repair.html', form_data=request.form,
                                       repair=repair, edit_mode=True)

        repair.estimated_cost = cost
        repair.date_updated = datetime.utcnow()
        db.session.commit()
        flash(f'Repair order for {repair.customer_name} updated successfully!', 'success')
        return redirect(url_for('index'))

    return render_template('add_repair.html', form_data={}, repair=repair, edit_mode=True)


@app.route('/delete/<int:repair_id>', methods=['POST'])
def delete_repair(repair_id):
    repair = RepairOrder.query.get_or_404(repair_id)
    customer_name = repair.customer_name
    db.session.delete(repair)
    db.session.commit()
    flash(f'Repair order for {customer_name} has been deleted.', 'warning')
    return redirect(url_for('index'))


@app.route('/view/<int:repair_id>')
def view_repair(repair_id):
    repair = RepairOrder.query.get_or_404(repair_id)
    return render_template('view_repair.html', repair=repair)


if __name__ == '__main__':
    app.run(debug=True)
