from flask import Flask, render_template, request, redirect, url_for


app = Flask(__name__)


class Customer:
    def __init__(self, name, phone_number):
        self.name = name
        self.phone = phone_number


class Car:
    def __init__(self, brand, model, daily_price, image):
        self.brand = brand
        self.model = model
        self.daily_price = daily_price
        self.image = image
        self.availability = True
        self.customer = None

    def calculate_price(self, days):
        return self.daily_price * days

    def rent(self, customer):
        self.availability = False
        self.customer = customer

    def return_car(self):
        self.availability = True
        self.customer = None


cars = [
    Car("Audi", "A8", 5000,
        "https://platform.cstatic-images.com/in/v2/stock_photos/c39846c0-a3b2-41c1-be0a-f8d6b9a8470d/07840c24-6315-453f-af3a-156b633850d3.png"),

    Car("Porsche", "Taycan", 10000,
        "https://images.finder.porsche.com/da9a0077-c456-4544-ace8-273a09957ec7/960"),

    Car("Ford", "Mustang", 7500,
        "https://vehicle-images.carscommerce.inc/stock-images/chrome/5d812e6ef2c419ed88a7c68714018f79.png"),

    Car("BMW", "520i", 3450,
        "https://mediapool.bmwgroup.com/cache/P9/202406/P90554942/P90554942-the-new-bmw-520i-still-shot-05-2023-2000px.jpg"),

    Car("Suzuki", "Swift", 2000,
        "https://cdn.suzuki.co.uk/suzuki-gb/hf4b0n10/swift-module-50-alpha-motion-mobile-2x.png?format=webp&quality=80&width=1920")
]


@app.route("/")
def home():
    return render_template("index.html", cars=cars)


@app.route("/rent/<int:car_id>", methods=["GET", "POST"])
def rent_car(car_id):

    if car_id < 0 or car_id >= len(cars):
        return redirect(url_for("home"))

    car = cars[car_id]
    error = None

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()

        try:
            days = int(request.form.get("days", "0"))
        except ValueError:
            days = 0

        if not car.availability:
            error = "This car is not available!"

        elif name == "" or phone == "":
            error = "Please fill in all fields!"

        elif days < 1:
            error = "Please enter valid rental days!"

        else:
            total_price = car.calculate_price(days)

            return render_template(
                "rent.html",
                car=car,
                car_id=car_id,
                confirmation=True,
                name=name,
                phone=phone,
                days=days,
                total_price=total_price
            )

    return render_template(
        "rent.html",
        car=car,
        error=error,
        confirmation=False,
        success=False
    )


@app.route("/confirm/<int:car_id>", methods=["POST"])
def confirm_rental(car_id):

    if car_id < 0 or car_id >= len(cars):
        return redirect(url_for("home"))

    car = cars[car_id]

    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()

    try:
        days = int(request.form.get("days", "0"))
    except ValueError:
        days = 0

    if not car.availability:
        return redirect(url_for("home"))

    if name == "" or phone == "" or days < 1:
        return redirect(url_for("home"))

    customer = Customer(name, phone)

    car.rent(customer)

    total_price = car.calculate_price(days)

    return render_template(
        "rent.html",
        car=car,
        success=True,
        confirmation=False,
        customer=customer,
        days=days,
        total_price=total_price
    )


if __name__ == "__main__":
    app.run(debug=True)