import os
from datetime import datetime, timedelta

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-for-production")

database_url = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost/airport_ops",
)

# Railway's MYSQL_URL uses mysql://. SQLAlchemy needs the driver named explicitly.
if database_url.startswith("mysql://"):
    database_url = database_url.replace(
        "mysql://", "mysql+pymysql://", 1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 280,
    "pool_size": 2,
    "max_overflow": 0,
}

db = SQLAlchemy(app)


class Airline(db.Model):
    __tablename__ = "airlines"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    code = db.Column(db.String(3), nullable=False, unique=True)
    country = db.Column(db.String(80), nullable=False)


class Aircraft(db.Model):
    __tablename__ = "aircraft"

    id = db.Column(db.Integer, primary_key=True)
    registration = db.Column(db.String(12), nullable=False, unique=True)
    model = db.Column(db.String(80), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    airline_id = db.Column(
        db.Integer,
        db.ForeignKey("airlines.id"),
        nullable=False,
    )

    airline = db.relationship("Airline")


class Gate(db.Model):
    __tablename__ = "gates"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(8), nullable=False, unique=True)
    terminal = db.Column(db.String(30), nullable=False)
    status = db.Column(
        db.String(20),
        nullable=False,
        default="Available",
    )


class Staff(db.Model):
    __tablename__ = "staff"

    id = db.Column(db.Integer, primary_key=True)
    employee_no = db.Column(db.String(16), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(60), nullable=False)
    shift = db.Column(db.String(30), nullable=False)
    terminal = db.Column(db.String(30), nullable=False)


class Flight(db.Model):
    __tablename__ = "flights"

    id = db.Column(db.Integer, primary_key=True)
    flight_no = db.Column(db.String(10), nullable=False, unique=True)
    origin = db.Column(db.String(80), nullable=False)
    destination = db.Column(db.String(80), nullable=False)
    scheduled_time = db.Column(db.DateTime, nullable=False)
    direction = db.Column(db.String(12), nullable=False)
    status = db.Column(
        db.String(20),
        nullable=False,
        default="On time",
    )
    airline_id = db.Column(
        db.Integer,
        db.ForeignKey("airlines.id"),
        nullable=False,
    )
    aircraft_id = db.Column(
        db.Integer,
        db.ForeignKey("aircraft.id"),
        nullable=False,
    )
    gate_id = db.Column(
        db.Integer,
        db.ForeignKey("gates.id"),
        nullable=True,
    )

    airline = db.relationship("Airline")
    aircraft = db.relationship("Aircraft")
    gate = db.relationship("Gate")


@app.route("/")
def dashboard():
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today_start + timedelta(days=1)

    flights = (
        Flight.query
        .filter(
            Flight.scheduled_time >= today_start,
            Flight.scheduled_time < tomorrow,
        )
        .order_by(Flight.scheduled_time)
        .limit(8)
        .all()
    )

    next_flight = (
        Flight.query
        .filter(Flight.scheduled_time >= now)
        .order_by(Flight.scheduled_time)
        .first()
    )

    counts = {
        "flights_today": Flight.query.filter(
            Flight.scheduled_time >= today_start,
            Flight.scheduled_time < tomorrow,
        ).count(),
        "arrivals_today": Flight.query.filter(
            Flight.scheduled_time >= today_start,
            Flight.scheduled_time < tomorrow,
            Flight.direction == "Arrival",
        ).count(),
        "departures_today": Flight.query.filter(
            Flight.scheduled_time >= today_start,
            Flight.scheduled_time < tomorrow,
            Flight.direction == "Departure",
        ).count(),
        "aircraft": Aircraft.query.count(),
        "staff": Staff.query.count(),
        "delayed_today": Flight.query.filter(
            Flight.scheduled_time >= today_start,
            Flight.scheduled_time < tomorrow,
            Flight.status == "Delayed",
        ).count(),
        "available_gates": Gate.query.filter_by(
            status="Available"
        ).count(),
    }

    gates = Gate.query.order_by(Gate.terminal, Gate.code).all()

    return render_template(
        "dashboard.html",
        flights=flights,
        next_flight=next_flight,
        counts=counts,
        gates=gates,
        today=now.strftime("%A, %d %B %Y"),
        section="Overview",
    )


@app.route("/flights")
def flights_page():
    flights = Flight.query.order_by(Flight.scheduled_time.asc()).all()

    return render_template(
        "flights.html",
        flights=flights,
        airlines=Airline.query.order_by(Airline.name).all(),
        aircraft=Aircraft.query.order_by(Aircraft.registration).all(),
        gates=Gate.query.order_by(Gate.code).all(),
        section="Flights",
    )


@app.route("/flights/add", methods=["POST"])
def add_flight():
    try:
        flight = Flight(
            flight_no=request.form["flight_no"].strip().upper(),
            origin=request.form["origin"].strip(),
            destination=request.form["destination"].strip(),
            scheduled_time=datetime.fromisoformat(
                request.form["scheduled_time"]
            ),
            direction=request.form["direction"],
            status=request.form["status"],
            airline_id=int(request.form["airline_id"]),
            aircraft_id=int(request.form["aircraft_id"]),
            gate_id=(
                int(request.form["gate_id"])
                if request.form.get("gate_id")
                else None
            ),
        )

        db.session.add(flight)
        db.session.commit()
        flash(f"Flight {flight.flight_no} added.", "success")

    except Exception as exc:
        db.session.rollback()
        flash(
            "Could not add flight. Check required fields and "
            f"unique flight number. ({exc})",
            "error",
        )

    return redirect(url_for("flights_page"))


@app.route("/flights/<int:flight_id>/status", methods=["POST"])
def update_status(flight_id):
    flight = db.get_or_404(Flight, flight_id)
    flight.status = request.form["status"]
    db.session.commit()

    flash(f"{flight.flight_no} status updated.", "success")
    return redirect(request.referrer or url_for("flights_page"))


@app.route("/directory/<kind>")
def directory(kind):
    config = {
        "airlines": (
            "Airlines",
            Airline,
            ["name", "code", "country"],
        ),
        "aircraft": (
            "Aircraft",
            Aircraft,
            ["registration", "model", "capacity", "airline"],
        ),
        "gates": (
            "Gates",
            Gate,
            ["code", "terminal", "status"],
        ),
        "staff": (
            "Staff",
            Staff,
            ["employee_no", "name", "role", "shift", "terminal"],
        ),
    }

    if kind not in config:
        return redirect(url_for("dashboard"))

    title, model, fields = config[kind]
    records = model.query.order_by(model.id.desc()).all()

    return render_template(
        "directory.html",
        title=title,
        records=records,
        fields=fields,
        section=title,
    )


@app.cli.command("init-db")
def init_db():
    """Create the tables in the configured MySQL database."""
    db.create_all()
    print("Airport operations tables created.")


@app.cli.command("seed-demo")
def seed_demo():
    """Add realistic starter data to an empty database."""
    if Airline.query.first():
        print("Database already contains data; no demo rows added.")
        return

    airlines = [
        Airline(name="IndiGo", code="6E", country="India"),
        Airline(name="Air India", code="AI", country="India"),
        Airline(name="Emirates", code="EK", country="UAE"),
    ]
    db.session.add_all(airlines)
    db.session.flush()

    gates = [
        Gate(code="A12", terminal="Terminal 1", status="Occupied"),
        Gate(code="A14", terminal="Terminal 1"),
        Gate(code="B03", terminal="Terminal 2", status="Occupied"),
        Gate(code="B05", terminal="Terminal 2"),
    ]
    db.session.add_all(gates)
    db.session.flush()

    aircraft = [
        Aircraft(
            registration="VT-IFX",
            model="Airbus A320neo",
            capacity=180,
            airline=airlines[0],
        ),
        Aircraft(
            registration="VT-ANB",
            model="Airbus A350-900",
            capacity=316,
            airline=airlines[1],
        ),
        Aircraft(
            registration="A6-EQK",
            model="Boeing 777-300ER",
            capacity=354,
            airline=airlines[2],
        ),
    ]
    db.session.add_all(aircraft)

    staff = [
        Staff(
            employee_no="EMP-1042",
            name="Aarav Mehta",
            role="Ground Operations",
            shift="Morning",
            terminal="Terminal 1",
        ),
        Staff(
            employee_no="EMP-1088",
            name="Diya Nair",
            role="Gate Coordinator",
            shift="Evening",
            terminal="Terminal 2",
        ),
        Staff(
            employee_no="EMP-1130",
            name="Kabir Shah",
            role="Airside Safety",
            shift="Morning",
            terminal="Terminal 1",
        ),
    ]
    db.session.add_all(staff)

    flights = [
        Flight(
            flight_no="6E 214",
            origin="Mumbai (BOM)",
            destination="Delhi (DEL)",
            scheduled_time=datetime(2026, 11, 28, 9, 20),
            direction="Departure",
            status="On time",
            airline=airlines[0],
            aircraft=aircraft[0],
            gate=gates[0],
        ),
        Flight(
            flight_no="AI 803",
            origin="Delhi (DEL)",
            destination="Bengaluru (BLR)",
            scheduled_time=datetime(2026, 11, 28, 10, 5),
            direction="Departure",
            status="Boarding",
            airline=airlines[1],
            aircraft=aircraft[1],
            gate=gates[2],
        ),
        Flight(
            flight_no="EK 501",
            origin="Dubai (DXB)",
            destination="Mumbai (BOM)",
            scheduled_time=datetime(2026, 11, 28, 10, 40),
            direction="Arrival",
            status="Delayed",
            airline=airlines[2],
            aircraft=aircraft[2],
        ),
        Flight(
            flight_no="6E 631",
            origin="Chennai (MAA)",
            destination="Mumbai (BOM)",
            scheduled_time=datetime(2026, 11, 28, 11, 15),
            direction="Arrival",
            status="On time",
            airline=airlines[0],
            aircraft=aircraft[0],
        ),
    ]
    db.session.add_all(flights)
    db.session.commit()

    print("Demo airlines, aircraft, gates, staff, and flights added.")


if __name__ == "__main__":
    app.run(debug=True)
