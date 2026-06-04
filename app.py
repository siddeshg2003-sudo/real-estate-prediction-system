print("App started...")
from flask import Flask, render_template, request
import pandas as pd
import pickle
import mysql.connector

app = Flask(__name__)
app.secret_key = "mysecretkey123" 

# Load models
price_model = pickle.load(open("house_price_model.pkl", "rb"))
type_model = pickle.load(open("house_type_model.pkl", "rb"))

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",   # change if needed
    database="house_db"
)

cursor = db.cursor()

@app.route("/")
def home():
    return render_template("login.html")


from flask import redirect, url_for, session

@app.route("/start", methods=["POST"])
def start():
    session["name"] = request.form["name"]
    session["phone"] = request.form["phone"]

    return redirect(url_for("predict_page"))  # ✅ redirect

@app.route("/predict_page")
def predict_page():
    return render_template("index.html")
from flask import session

@app.route("/dashboard")
def dashboard():
    cursor.execute("SELECT * FROM predictions ORDER BY id DESC")
    data = cursor.fetchall()

    name = session.get("name")
    phone = session.get("phone")

    return render_template(
        "dashboard.html",
        data=data,
        name=name,
        phone=phone
    )




@app.route("/predict", methods=["POST"])
def predict():

    location = request.form["location"]
    area = int(request.form["area"])
    bedrooms = int(request.form["bedrooms"])
    balcony = int(request.form["balcony"])
    parking = int(request.form["parking"])
    floor = int(request.form["floor"])
    furnishing = request.form["furnishing"]

    # ✅ Create dataframe with SAME column names used in training
    user_input = pd.DataFrame([{
        "location": location,
        "area_sqft": area,
        "bedrooms": bedrooms,
        "balcony": balcony,
        "parking": parking,
        "floor": floor,
        "furnishing": furnishing
    }])

    # ✅ Predict directly
    price = price_model.predict(user_input)[0]
    
    type_input = user_input.copy()
    type_input["price"] = price
    
    house_type = type_model.predict(type_input)[0]
    
    # 🔥 SAVE TO DATABASE
    print("Before saving to DB")
    sql = """
    INSERT INTO predictions 
    (location, area, bedrooms, balcony, parking, floor, furnishing, price, house_type)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        location,
        area,
        bedrooms,
        balcony,
        parking,
        floor,
        furnishing,
        float(price),
        str(house_type)
    )

    cursor.execute(sql, values)
    db.commit()
    print("After saving to DB ✅")

    return render_template(
        "index.html",
        price=round(price),
        house_type=house_type
    )

   
if __name__ == "__main__":
    app.run(debug=True)
    
    


